#!/usr/bin/env python3
"""Detect when Matías looks down (reading the script) using Apple Vision face landmarks.

Writes mirada.json in the work folder: intervals in raw-video seconds where the eyes are
lowered. montar.py uses it to warn about camera pieces that would show him reading.
  mirada.py <trabajo>            analyse crudo.* and write mirada.json
  mirada.py <trabajo> --linea    also print a text timeline (# looking, _ reading)
"""

from pathlib import Path
import argparse
import csv
import io
import json
import statistics
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from herramientas import FFMPEG  # noqa: E402

FUENTE_SWIFT = Path(__file__).resolve().parent / "mirada.swift"
BINARIO = Path.home() / ".cache" / "aftercode-reels" / "mirada"
FPS = 10
UMBRAL = 0.80  # eye opening below 80% of the video's median = looking down
MINIMO = 0.3  # ignore blinks shorter than this (seconds)


def compilar() -> Path:
    if not BINARIO.is_file() or BINARIO.stat().st_mtime < FUENTE_SWIFT.stat().st_mtime:
        BINARIO.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["swiftc", "-O", str(FUENTE_SWIFT), "-o", str(BINARIO)], check=True)
    return BINARIO


def medir(video: Path) -> list[tuple[float, float]]:
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([FFMPEG, "-loglevel", "error", "-i", str(video), "-vf", f"fps={FPS},scale=360:-1",
                        "-start_number", "0", f"{tmp}/%07d.jpg"], check=True)
        # Rename frame index to milliseconds so the Swift helper can report times.
        for cuadro in Path(tmp).glob("*.jpg"):
            cuadro.rename(cuadro.with_name(f"m{int(cuadro.stem) * 1000 // FPS:08d}.jpg"))
        salida = subprocess.run([str(compilar()), tmp], capture_output=True, text=True, check=True).stdout
    filas = []
    for fila in csv.DictReader(io.StringIO(salida)):
        apertura = float(fila["apertura"]) if fila["apertura"] not in ("", "nan") else float("nan")
        filas.append((int(fila["ms"].lstrip("m")) / 1000, apertura))
    return filas


def intervalos(filas: list[tuple[float, float]]) -> tuple[list[list[float]], float]:
    validas = [a for _, a in filas if a == a]
    mediana = statistics.median(validas) if validas else 0.0
    abajo, inicio = [], None
    for t, a in filas:
        baja = a != a or a < mediana * UMBRAL  # no face detected counts as not looking at camera
        if baja and inicio is None:
            inicio = t
        if not baja and inicio is not None:
            if t - inicio >= MINIMO:
                abajo.append([round(inicio, 2), round(t, 2)])
            inicio = None
    if inicio is not None:
        abajo.append([round(inicio, 2), round(filas[-1][0] + 1 / FPS, 2)])
    return abajo, mediana


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trabajo", type=Path)
    parser.add_argument("--linea", action="store_true")
    args = parser.parse_args()
    video = next(args.trabajo.glob("crudo.*"))
    filas = medir(video)
    abajo, mediana = intervalos(filas)
    (args.trabajo / "mirada.json").write_text(json.dumps({"mediana_apertura": round(mediana, 3), "abajo": abajo}, indent=1))
    if args.linea:
        texto = ""
        for t, a in filas:
            if abs(t - round(t)) < 1e-6:
                texto += f"|{int(round(t))}"
            texto += "_" if (a != a or a < mediana * UMBRAL) else "#"
        print(texto)
    print(f"Mirando abajo: {', '.join(f'{a:.1f}-{b:.1f}' for a, b in abajo) or 'nunca'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
