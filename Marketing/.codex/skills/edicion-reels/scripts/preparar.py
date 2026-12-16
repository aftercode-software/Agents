#!/usr/bin/env python3
"""Prepare a raw talking-head video for editing.

Copies the raw file into a work folder outside the repo, transcribes it with
whisper.cpp (sentences and word timestamps), detects the spoken blocks between
pauses and writes bloques.json for the agent to build plan.json from.
"""

from pathlib import Path
import argparse
import datetime
import json
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from herramientas import FFMPEG, FFPROBE, buscar_modelo, chequear, leer_srt  # noqa: E402

ASSETS = Path(__file__).resolve().parents[1] / "assets"
FUENTES = Path.home() / ".cache" / "aftercode-reels" / "fonts"
PESOS = ("Medium", "SemiBold", "Bold", "ExtraBold")


def asegurar_fuentes(destino: Path) -> None:
    FUENTES.mkdir(parents=True, exist_ok=True)
    destino.mkdir(parents=True, exist_ok=True)
    for peso in PESOS:
        archivo = FUENTES / f"Poppins-{peso}.ttf"
        locales = [Path.home() / "Library" / "Fonts" / archivo.name,
                   *sorted((Path.home() / "Movies" / "Aftercode").glob(f"*/fonts/{archivo.name}"))]
        copia = next((f for f in locales if f.is_file()), None)
        if not archivo.is_file() and copia:
            shutil.copy2(copia, archivo)
        if not archivo.is_file():
            url = f"https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-{peso}.ttf"
            subprocess.run(["curl", "-sSfL", "--max-time", "60", "-o", str(archivo), url], check=True)
        shutil.copy2(archivo, destino / archivo.name)


def escribir_srt(palabras: list) -> str:
    def marca(x: float) -> str:
        ms = round(x * 1000)
        h, resto = divmod(ms, 3600000)
        m, resto = divmod(resto, 60000)
        seg, ms = divmod(resto, 1000)
        return f"{h:02d}:{m:02d}:{seg:02d},{ms:03d}"
    return "".join(f"{i}\n{marca(a)} --> {marca(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(palabras, 1))


def regiones_habladas(audio: Path, duracion: float) -> list[tuple[float, float]]:
    salida = subprocess.run(
        [FFMPEG, "-hide_banner", "-i", str(audio), "-af", "silencedetect=noise=-35dB:d=0.35", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    inicios = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", salida)]
    fines = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", salida)]
    regiones, cursor = [], 0.0
    for inicio, fin in zip(inicios, fines + [duracion] * (len(inicios) - len(fines))):
        if inicio - cursor > 0.15:
            regiones.append((cursor, inicio))
        cursor = fin
    if duracion - cursor > 0.15:
        regiones.append((cursor, duracion))
    return regiones


def retranscribir(trabajo: Path, desde: float, hasta: float, modelo: Path) -> int:
    """Re-transcribe one stretch, phrase by phrase (whisper drifts across silences), replacing those words."""
    audio = trabajo / "audio.wav"
    tramo = trabajo / ".tramo.wav"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", f"{desde:.3f}", "-t", f"{hasta - desde:.3f}",
                    "-i", str(audio), str(tramo)], check=True)
    regiones = regiones_habladas(tramo, hasta - desde)
    tramo.unlink(missing_ok=True)
    nuevas = []
    temporal = trabajo / ".bloque.wav"
    for ini, fin in regiones:
        ini, fin = desde + max(0.0, ini - 0.08), desde + min(hasta - desde, fin + 0.15)
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", f"{ini:.3f}", "-t", f"{fin - ini:.3f}",
                        "-i", str(audio), str(temporal)], check=True)
        subprocess.run(["whisper-cli", "-m", str(modelo), "-l", "es", "-ml", "1", "-sow", "-osrt",
                        "-of", str(trabajo / ".bloque"), "-f", str(temporal)], capture_output=True, check=True)
        nuevas += [(a + ini, min(b + ini, fin), t) for a, b, t in leer_srt(trabajo / ".bloque.srt")]
    for resto in (temporal, trabajo / ".bloque.srt"):
        resto.unlink(missing_ok=True)
    viejas = leer_srt(trabajo / "palabras_crudo.srt")
    todas = sorted([p for p in viejas if not desde <= p[0] < hasta] + nuevas)
    (trabajo / "palabras_crudo.srt").write_text(escribir_srt(todas), encoding="utf-8")
    print(" ".join(f"{t}@{a:.2f}" for a, _, t in nuevas))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", nargs="?", type=Path)
    parser.add_argument("--trabajo", type=Path, help="carpeta de trabajo (por defecto ~/Movies/Aftercode/<fecha>-<nombre>)")
    parser.add_argument("--nombre", help="nombre corto para la carpeta, por ejemplo te-cotizaron")
    parser.add_argument("--modelo", help="modelo ggml de whisper.cpp")
    parser.add_argument("--check", action="store_true", help="solo verificar herramientas")
    parser.add_argument("--retranscribir", nargs=2, type=float, metavar=("DESDE", "HASTA"),
                        help="volver a transcribir solo ese tramo del crudo (cuando whisper amontona palabras en un instante)")
    args = parser.parse_args()
    if args.check:
        return chequear()
    if args.retranscribir:
        if not args.trabajo:
            parser.error("--retranscribir necesita --trabajo con la carpeta ya preparada")
        return retranscribir(args.trabajo, *args.retranscribir, buscar_modelo(args.modelo))
    if not args.video or not args.video.is_file():
        parser.error("indicar un video existente")
    modelo = buscar_modelo(args.modelo)
    if not modelo:
        raise SystemExit("Falta el modelo de whisper.cpp; correr --check.")

    nombre = args.nombre or re.sub(r"[^a-z0-9]+", "-", args.video.stem.lower()).strip("-")
    trabajo = args.trabajo or Path.home() / "Movies" / "Aftercode" / f"{datetime.date.today()}-{nombre}"
    trabajo.mkdir(parents=True, exist_ok=True)
    crudo = trabajo / f"crudo{args.video.suffix.lower()}"
    if not crudo.exists():
        shutil.copy2(args.video, crudo)
    asegurar_fuentes(trabajo / "fonts")
    graficos = trabajo / "graficos"
    graficos.mkdir(exist_ok=True)
    for archivo in ASSETS.iterdir():
        if not (graficos / archivo.name).exists():
            shutil.copy2(archivo, graficos / archivo.name)

    duracion = float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(crudo)],
                                     capture_output=True, text=True, check=True).stdout)
    audio = trabajo / "audio.wav"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(crudo), "-ar", "16000", "-ac", "1", str(audio)], check=True)
    bloques, todas = [], []
    temporal = trabajo / ".bloque.wav"
    for n, (inicio, fin) in enumerate(regiones_habladas(audio, duracion), 1):
        inicio, fin = max(0.0, inicio - 0.1), min(duracion, fin + 0.18)
        # Whisper places words badly across long silences, so each spoken block is transcribed alone.
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", f"{inicio:.3f}", "-t", f"{fin - inicio:.3f}",
                        "-i", str(audio), str(temporal)], check=True)
        subprocess.run(["whisper-cli", "-m", str(modelo), "-l", "es", "-ml", "1", "-sow", "-osrt",
                        "-of", str(trabajo / ".bloque"), "-f", str(temporal)], capture_output=True, check=True)
        palabras = [(a + inicio, min(b + inicio, fin), t) for a, b, t in leer_srt(trabajo / ".bloque.srt")]
        if not palabras:
            continue
        todas.extend(palabras)
        bloques.append({
            "n": n,
            "inicio": round(inicio, 2),
            "fin": round(fin, 2),
            "texto": " ".join(t for _, _, t in palabras),
            "palabras": [[round(a, 2), round(b, 2), t] for a, b, t in palabras],
        })
    for resto in (temporal, trabajo / ".bloque.srt"):
        resto.unlink(missing_ok=True)
    (trabajo / "palabras_crudo.srt").write_text(escribir_srt(todas), encoding="utf-8")
    (trabajo / "bloques.json").write_text(json.dumps({"fuente": crudo.name, "duracion": round(duracion, 2), "bloques": bloques},
                                                     ensure_ascii=False, indent=1), encoding="utf-8")
    # Where he looks down to read the script: montar.py never shows his face there.
    subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "mirada.py"), str(trabajo)], check=True)
    print(f"Carpeta de trabajo: {trabajo}")
    print(f"Duración del crudo: {duracion:.1f} s · {len(bloques)} bloques")
    for b in bloques:
        print(f"{b['n']:>3}  {b['inicio']:6.2f} → {b['fin']:6.2f}  {b['texto']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
