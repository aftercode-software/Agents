#!/usr/bin/env python3
"""Render an HTML/CSS animation to a 1080x1920 PNG sequence at 30 fps.

The page must pause its animations at the time given in the URL hash
(see assets/plantilla_anim.html). Frames go to f_<name>/ next to the HTML.
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import shutil
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, str(Path(__file__).resolve().parent))
from herramientas import CHROME, FFMPEG  # noqa: E402

FPS = 30


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("duracion", type=float, help="segundos")
    parser.add_argument("--hilos", type=int, default=8)
    parser.add_argument("--muestra", action="store_true", help="armar muestra.jpg con 10 cuadros para revisar")
    args = parser.parse_args()
    html = args.html.resolve()
    salida = html.parent / f"f_{html.stem}"
    if salida.exists():
        shutil.rmtree(salida)
    salida.mkdir()
    perfiles = tempfile.mkdtemp(prefix="anim-chrome-")
    locales = threading.local()

    def cuadro(i: int) -> None:
        destino = salida / f"{i:04d}.png"
        # Headless Chrome sometimes hangs on a frame: time out and retry with a fresh profile.
        for _ in range(4):
            if not hasattr(locales, "perfil"):
                locales.perfil = tempfile.mkdtemp(dir=perfiles)
            try:
                subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                                "--window-size=1080,1920", "--virtual-time-budget=1500", f"--user-data-dir={locales.perfil}",
                                f"--screenshot={destino}", f"file://{html}#{i / FPS:.4f}"], capture_output=True, timeout=30)
            except subprocess.TimeoutExpired:
                del locales.perfil
            if destino.is_file():
                return

    total = round(args.duracion * FPS)
    with ThreadPoolExecutor(args.hilos) as pool:
        list(pool.map(cuadro, range(total)))
    shutil.rmtree(perfiles, ignore_errors=True)
    hechos = len(list(salida.glob("*.png")))
    print(f"{html.stem}: {hechos} de {total} cuadros en {salida}")
    if args.muestra and hechos:
        indices = [round(k * (hechos - 1) / 9) for k in range(10)]
        entradas = sum((["-i", str(salida / f"{i:04d}.png")] for i in indices), [])
        escalas = "".join(f"[{k}]scale=216:-1[s{k}];" for k in range(10))
        grilla = escalas + "[s0][s1][s2][s3][s4]hstack=5[a];[s5][s6][s7][s8][s9]hstack=5[b];[a][b]vstack"
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", *entradas, "-filter_complex", grilla,
                        str(html.parent / f"muestra_{html.stem}.jpg")], check=True)
        print(f"Muestra: {html.parent / f'muestra_{html.stem}.jpg'}")
    return 0 if hechos == total else 1


if __name__ == "__main__":
    sys.exit(main())
