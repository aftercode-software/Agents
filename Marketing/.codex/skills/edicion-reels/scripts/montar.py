#!/usr/bin/env python3
"""Assemble a reel from plan.json: camera and animation pieces, pill subtitles, -14 LUFS.

Run from anywhere; paths in the plan are relative to the plan's folder.
  montar.py plan.json --tiempos   word times relative to each animation (to sync the HTML)
  montar.py plan.json             build cortado.mp4, subtitles and the final video
"""

from pathlib import Path
import argparse
import json
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from herramientas import FFMPEG, FFPROBE, leer_srt  # noqa: E402
import subtitulos  # noqa: E402

FPS = 30
MARGEN_MIRADA = 0.2  # seconds of safety around each looking-down interval
# Background-noise cleanup before loudness normalisation (chosen by ear on 24/11/2026).
LIMPIEZA = {
    "no": "",
    "suave": "highpass=f=80,afftdn=nr=12:nf=-47:tn=1,",
    "media": "highpass=f=90,afftdn=nr=20:nf=-46:tn=1,agate=threshold=0.012:ratio=3:attack=5:release=200,",
}
VIDEO = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS)]
AUDIO = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]


def cargar(plan_path: Path) -> dict:
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    for pieza in plan["piezas"]:
        pieza["desde_manual"] = "desde" in pieza
    return calcular(plan)


def calcular(plan: dict) -> dict:
    cursor, grupos = 0.0, {}
    for pieza in plan["piezas"]:
        pieza["dur"] = round(pieza["fin"] - pieza["inicio"], 3)
        pieza["en_corte"] = round(cursor, 3)
        cursor += pieza["dur"]
        if pieza["tipo"] == "anim":
            usado = grupos.get(pieza["frames"], 0.0)
            if not pieza.get("desde_manual"):
                pieza["desde"] = round(usado, 3)
            grupos[pieza["frames"]] = max(usado, pieza["desde"] + pieza["dur"])
    plan["duracion"] = round(cursor, 3)
    plan["animaciones"] = grupos
    return plan


def ajustar_por_mirada(plan: dict, base: Path, palabras: list) -> list[str]:
    """Never show Matías reading: trim silent edges of camera pieces where he looks down,
    and mark the spoken ones to be covered with the title card."""
    archivo = base / "mirada.json"
    if not archivo.is_file():
        return ["Sin mirada.json: correr mirada.py antes de montar."]
    abajo = []
    for a, b in sorted(json.loads(archivo.read_text())["abajo"]):
        if abajo and a - abajo[-1][1] < 0.3:  # glances a blink apart are one look-down
            abajo[-1][1] = max(abajo[-1][1], b)
        else:
            abajo.append([a, b])
    notas = []
    modo = plan.get("cubrir_con", "cortar")
    for n, pieza in enumerate(plan["piezas"]):
        if pieza["tipo"] != "cam":
            continue
        pieza.setdefault("cubrir", [])
        # Tight edges: he tends to glance at the script right before and after speaking.
        dichas = [p for p in palabras if pieza["inicio"] <= (p[0] + p[1]) / 2 < pieza["fin"]]
        if dichas and not pieza.get("bordes_manuales"):
            pieza["inicio"] = round(max(pieza["inicio"], dichas[0][0] - 0.15), 2)
            pieza["fin"] = round(min(pieza["fin"], dichas[-1][1] + 0.25), 2)
        for a, b in abajo:
            if min(b, pieza["fin"]) - max(a, pieza["inicio"]) <= 0.05:
                continue
            habladas = [p for p in palabras if pieza["inicio"] <= (p[0] + p[1]) / 2 < pieza["fin"]]
            if a > pieza["inicio"] and all(p[1] <= a + 0.05 for p in habladas):
                # Eyes start dropping a little before the detector fires: cut 0.2 s earlier, never inside a word.
                ultima = max((p[1] for p in habladas), default=pieza["inicio"])
                pieza["fin"] = round(max(a - MARGEN_MIRADA, ultima + 0.05), 2)
                notas.append(f"pieza {n}: corto el final en {pieza['fin']:.2f} (mira abajo desde {a:.2f}, en silencio)")
            elif b < pieza["fin"] and all(p[0] >= b - 0.05 for p in habladas):
                primera = min((p[0] for p in habladas), default=pieza["fin"])
                pieza["inicio"] = round(min(b + MARGEN_MIRADA, primera - 0.05), 2)
                notas.append(f"pieza {n}: corto el inicio en {pieza['inicio']:.2f} (mira abajo hasta {b:.2f}, en silencio)")
            else:
                tramo = [max(a - MARGEN_MIRADA, pieza["inicio"]), min(b + MARGEN_MIRADA, pieza["fin"])]
                if tramo[1] - tramo[0] < 0.6:  # a flash of the card looks like a glitch: show it at least 0.6 s
                    if tramo[1] >= pieza["fin"] - 0.01:
                        tramo[0] = max(pieza["inicio"], tramo[1] - 0.6)
                    else:
                        tramo[1] = min(pieza["fin"], tramo[0] + 0.6)
                tramo = [round(tramo[0], 2), round(tramo[1], 2)]
                if modo == "cortar":
                    # Matías' rule (30/11): always looking at the camera; cut the edge even if words are lost.
                    if tramo[0] <= pieza["inicio"] + 0.01:
                        nuevo = round(tramo[1], 2)
                        perdidas = [p[2] for p in habladas if p[0] < nuevo]
                        pieza["inicio"] = nuevo
                    elif tramo[1] >= pieza["fin"] - 0.01:
                        nuevo = round(tramo[0], 2)
                        perdidas = [p[2] for p in habladas if p[1] > nuevo]
                        pieza["fin"] = nuevo
                    else:
                        notas.append(f"pieza {n}: habla mirando abajo {tramo[0]}-{tramo[1]} en el medio de la toma: "
                                     "partir la pieza o elegir otra toma")
                        continue
                    notas.append(f"pieza {n}: corto {tramo[0]}-{tramo[1]} (mira abajo); se pierden: {' '.join(perdidas) or '—'}")
                    continue
                if modo == "nada":
                    # Matías' rule (30/11): camera parts are never covered; he is shown as recorded.
                    notas.append(f"pieza {n}: habla mirando abajo {tramo[0]}-{tramo[1]}: se deja a cámara (cubrir_con=nada)")
                    continue
                en_borde = tramo[1] >= pieza["fin"] - 0.01 or tramo[0] <= pieza["inicio"] + 0.01
                # A frozen face longer than ~0.7 s looks like the video hung: use the title card instead.
                if modo == "congelar" and en_borde and tramo[1] - tramo[0] <= 0.7:
                    notas.append(f"pieza {n}: habla mirando abajo {tramo[0]}-{tramo[1]}: se congela el último cuadro mirando a cámara")
                    pieza.setdefault("congelar", []).append(tramo)
                    continue
                notas.append(f"pieza {n}: habla mirando abajo {tramo[0]}-{tramo[1]}: se cubre con la placa")
                pieza["cubrir"].append(tramo)
    calcular(plan)
    return notas


def placas(plan: dict) -> list[str]:
    """ASS events with a full-screen title card over the raw ranges in each camera piece's `cubrir`."""
    texto = plan.get("placa", "").replace("<br>", "\\N")
    texto = re.sub(r"<span>(.*?)</span>", lambda m: "{\\c" + subtitulos.MAGENTA + "}" + m.group(1) + "{\\c&HFFFFFF&}", texto)
    eventos = []
    for pieza in plan["piezas"]:
        for a, b in pieza.get("cubrir", []):
            ini = subtitulos.tiempo_ass(a - pieza["inicio"] + pieza["en_corte"] - 0.05)
            fin = subtitulos.tiempo_ass(b - pieza["inicio"] + pieza["en_corte"] + 0.05)
            eventos.append(f"Dialogue: 0,{ini},{fin},Placa,,0,0,0,,{{\\an7\\pos(0,0)\\p1}}m 0 0 l 1080 0 1080 1920 0 1920{{\\p0}}")
            if texto:
                eventos.append(f"Dialogue: 0,{ini},{fin},PlacaTexto,,0,0,0,,{{\\an5\\pos(540,860)\\fad(60,0)}}{texto}")
    return eventos


def dentro(pieza: dict, a: float, b: float) -> bool:
    """A word belongs to the piece that contains its midpoint (cuts can start a few ms into a word)."""
    return pieza["inicio"] <= (a + b) / 2 < pieza["fin"]


def palabras_en_corte(plan: dict, palabras: list) -> list:
    """Map raw word timestamps onto the edited timeline."""
    salida = []
    for n, pieza in enumerate(plan["piezas"]):
        for a, b, t in palabras:
            if dentro(pieza, a, b):
                desplazo = pieza["en_corte"] - pieza["inicio"]
                salida.append([max(a, pieza["inicio"]) + desplazo, min(b, pieza["fin"]) + desplazo, t, n,
                               pieza["en_corte"] + pieza["dur"]])
    return salida


def tiempos(plan: dict, palabras: list) -> None:
    for frames, total in plan["animaciones"].items():
        print(f"\n== {frames}: renderizar {total + 0.1:.2f} s (incluye 0,1 s de margen)")
        for pieza in (p for p in plan["piezas"] if p.get("frames") == frames):
            for a, b, t in palabras:
                if dentro(pieza, a, b):
                    print(f"  {max(a, pieza['inicio']) - pieza['inicio'] + pieza['desde']:6.2f}  {t}")


def entradas_musica(plan: dict, base: Path) -> list[str]:
    musica = plan.get("musica")
    if not musica:
        return []
    archivo = Path(musica["archivo"]).expanduser()
    if not archivo.is_absolute():
        archivo = base / archivo
    return ["-stream_loop", "-1", "-i", str(archivo)]


def cadena_audio(plan: dict) -> str:
    """Voice cleanup, optional music bed ducked under the voice, then -14 LUFS."""
    voz = f"[0:a]{LIMPIEZA[plan.get('limpieza_audio', 'media')]}anull[voz]"
    musica = plan.get("musica")
    if not musica:
        return f"{voz};[voz]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    dur = plan["duracion"]
    return (f"{voz};[voz]asplit[vz][sc];"
            f"[1:a]volume={musica.get('volumen_db', -2)}dB,atrim=0:{dur:.2f},afade=t=out:st={max(0, dur - 1.8):.2f}:d=1.8[m];"
            "[m][sc]sidechaincompress=threshold=0.02:ratio=5:attack=25:release=450[md];"
            "[vz][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")


def correr(comando: list, cwd: Path | None = None) -> None:
    subprocess.run(comando, check=True, cwd=cwd)


def congelar(pieza: dict) -> str:
    """With cubrir_con=congelar: hold the last (or first) frame where he looks at the camera
    over a looking-down stretch at the end (or start) of the piece; the voice keeps playing."""
    filtros = ""
    for a, b in pieza.get("congelar", []):
        if b >= pieza["fin"] - 0.01:
            filtros += f"trim=end={a - pieza['inicio']:.3f},tpad=stop_mode=clone:stop_duration={pieza['fin'] - a:.3f},"
        elif a <= pieza["inicio"] + 0.01:
            filtros += (f"trim=start={b - pieza['inicio']:.3f},setpts=PTS-STARTPTS,"
                        f"tpad=start_mode=clone:start_duration={b - pieza['inicio']:.3f},")
    return filtros


def pieza_video(base: Path, fuente: Path, pieza: dict, salida: Path) -> None:
    dur = pieza["dur"]
    fundido = f"afade=t=in:d=0.03,afade=t=out:st={dur - 0.04:.3f}:d=0.04"
    if pieza["tipo"] == "cam":
        z = float(pieza.get("zoom", 1.0))
        foco = float(pieza.get("foco_y", 0.35))
        vf = (f"{congelar(pieza)}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
              f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*{foco},scale=1080:1920,setsar=1")
        correr([FFMPEG, "-y", "-loglevel", "error", "-ss", str(pieza["inicio"]), "-t", f"{dur:.3f}", "-i", str(fuente),
                "-vf", vf, "-af", fundido, *VIDEO, *AUDIO, str(salida)])
    elif pieza["tipo"] == "anim":
        cuadros = base / pieza["frames"]
        inicio = round(pieza["desde"] * FPS)
        if len(list(cuadros.glob("*.png"))) < inicio + round(dur * FPS) - 1:
            print(f"Aviso: {cuadros} tiene menos cuadros de los necesarios; se congela el último.", file=sys.stderr)
        correr([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(inicio),
                "-i", str(cuadros / "%04d.png"), "-ss", str(pieza["inicio"]), "-t", f"{dur:.3f}", "-i", str(fuente),
                "-filter_complex", f"[0]scale=1080:1920,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=2[v];[1:a]{fundido}[a]",
                "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}", *VIDEO, *AUDIO, str(salida)])
    else:
        raise SystemExit(f"Tipo de pieza desconocido: {pieza['tipo']}")


def hoja(video: Path, duracion: float, salida: Path) -> None:
    marcas = [duracion * (k + 0.5) / 8 for k in range(8)]
    temporales = []
    for k, t in enumerate(marcas):
        cuadro = salida.with_name(f".rev_{k}.jpg")
        correr([FFMPEG, "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", "-vf", "scale=270:-1", str(cuadro)])
        temporales.append(cuadro)
    correr([FFMPEG, "-y", "-loglevel", "error", *sum((["-i", str(c)] for c in temporales), []),
            "-filter_complex", "hstack=8", str(salida)])
    for c in temporales:
        c.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--tiempos", action="store_true", help="mostrar tiempos de palabras por animación y salir")
    parser.add_argument("--mirada", action="store_true", help="solo mostrar los ajustes por mirada (cortes y placas)")
    parser.add_argument("--solo-subtitulos", action="store_true", help="reusar cortado.mp4 y rehacer subtítulos y final")
    args = parser.parse_args()
    plan_path = args.plan.resolve()
    base = plan_path.parent
    plan = cargar(plan_path)
    fuente = base / plan.get("fuente", "crudo.mov")
    palabras = subtitulos.reemplazar(leer_srt(base / "palabras_crudo.srt"),
                                     plan.get("subtitulos", {}).get("reemplazos", []))

    for nota in ajustar_por_mirada(plan, base, palabras):
        print(f"MIRADA: {nota}", file=sys.stderr)
    if args.mirada:
        return 0
    if args.tiempos:
        tiempos(plan, palabras)
        return 0

    cortado = base / "cortado.mp4"
    if not args.solo_subtitulos:
        piezas = []
        for i, pieza in enumerate(plan["piezas"]):
            destino = base / f".pieza_{i:02d}.mp4"
            pieza_video(base, fuente, pieza, destino)
            piezas.append(destino)
        lista = base / ".piezas.txt"
        lista.write_text("".join(f"file '{p.name}'\n" for p in piezas))
        correr([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(cortado)])

    conf = plan.get("subtitulos", {})
    estilo = conf.get("estilo", "pastilla")
    lineas = subtitulos.eventos(subtitulos.corregir(palabras_en_corte(plan, palabras), conf.get("correcciones", {})),
                                set(conf.get("claves", [])), estilo, conf.get("palabras_por_bloque", 3))
    ass = base / "subtitulos.ass"
    ass.write_text(subtitulos.documento(placas(plan) + lineas, estilo), encoding="utf-8")
    final = base / plan.get("salida", "final.mp4")
    correr([FFMPEG, "-y", "-loglevel", "error", "-i", str(cortado), *entradas_musica(plan, base),
            "-filter_complex", f"[0:v]ass={ass.name}:fontsdir=fonts[v];{cadena_audio(plan)}",
            "-map", "[v]", "-map", "[a]", *VIDEO, *AUDIO, "-movflags", "+faststart", str(final)], cwd=base)
    duracion = float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final)],
                                    capture_output=True, text=True, check=True).stdout)
    hoja(final, duracion, base / "revision.jpg")
    print(f"Final: {final} ({duracion:.1f} s)\nRevisión: {base / 'revision.jpg'}\nSubtítulos: {ass}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
