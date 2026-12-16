#!/usr/bin/env python3
"""Make the reel cover (1080x1920 JPG): the video title over a frame of its animation.

  portada.py <trabajo>/plan.json [--cuadro 0.7] [--salida portada.jpg]
  portada.py <trabajo>/plan.json --fondo camara [--segundo S]
Matías prefers covers without his face (24/11/2026): by default the background is a frame of the
first animation (at 70% of it), darkened so the title reads. Uses plan["placa"] as the title
(<span> = magenta), inside the 3:4 area TikTok shows in the profile grid.
"""

from pathlib import Path
import argparse
import html
import json
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from herramientas import CHROME, FFMPEG  # noqa: E402


def elegir_segundo(plan: dict, base: Path) -> tuple[float, float]:
    """Middle of the longest looking-at-camera stretch inside the first camera piece."""
    pieza = next(p for p in plan["piezas"] if p["tipo"] == "cam")
    abajo = []
    if (base / "mirada.json").is_file():
        abajo = json.loads((base / "mirada.json").read_text())["abajo"]
    tramos, cursor = [], pieza["inicio"]
    for a, b in sorted(abajo):
        if b <= pieza["inicio"] or a >= pieza["fin"]:
            continue
        if a > cursor:
            tramos.append((cursor, a))
        cursor = max(cursor, b)
    if cursor < pieza["fin"]:
        tramos.append((cursor, pieza["fin"]))
    a, b = max(tramos, key=lambda t: t[1] - t[0]) if tramos else (pieza["inicio"], pieza["fin"])
    return (a + b) / 2, float(pieza.get("zoom", 1.0))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--segundo", type=float, help="segundo del crudo para la foto (por defecto se elige solo)")
    parser.add_argument("--salida", type=Path)
    parser.add_argument("--fondo", choices=("animacion", "camara"), default="animacion")
    parser.add_argument("--cuadro", type=float, default=0.7, help="posición dentro de la animación (0 a 1)")
    args = parser.parse_args()
    plan_path = args.plan.resolve()
    base = plan_path.parent
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    titulo = plan.get("placa") or ""
    segundo, zoom = elegir_segundo(plan, base)
    if args.segundo is not None:
        segundo = args.segundo
    fuente = base / plan.get("fuente", "crudo.mov")
    salida = (args.salida or base / "portada.jpg").resolve()
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        foto = Path(tmp) / "foto.jpg"
        anim = next((p for p in plan["piezas"] if p["tipo"] == "anim"), None)
        if args.fondo == "animacion" and anim:
            cuadros = sorted((base / anim["frames"]).glob("*.png"))
            elegido = cuadros[min(len(cuadros) - 1, int(len(cuadros) * args.cuadro))]
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(elegido), "-q:v", "2", str(foto)], check=True)
        else:
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", f"{segundo:.2f}", "-i", str(fuente), "-frames:v", "1",
                            "-vf", f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                                   f"crop=iw/{zoom}:ih/{zoom}:(iw-iw/{zoom})/2:(ih-ih/{zoom})*0.35,scale=1080:1920",
                            "-q:v", "2", str(foto)], check=True)
        # Title text comes from our own plan; escape everything except the <br>/<span> markup we use.
        seguro = html.escape(titulo).replace("&lt;br&gt;", "<br>").replace("&lt;span&gt;", "<span>").replace("&lt;/span&gt;", "</span>")
        pagina = Path(tmp) / "portada.html"
        sombra = ("linear-gradient(180deg,#16161d 0%,#16161d 24%,#16161d8c 34%,#16161d8c 52%,#16161ddd 64%,#16161df5 100%)"
                  if args.fondo == "animacion" and anim else
                  "linear-gradient(180deg,#16161d00 40%,#16161dcc 62%,#16161df2 100%)")
        pagina.write_text(f"""<html><head><meta charset="utf-8"><style>
@font-face{{font-family:P;src:url({(base / 'fonts' / 'Poppins-ExtraBold.ttf').as_uri()});font-weight:800}}
*{{margin:0}} html,body{{width:1080px;height:1920px;overflow:hidden}}
body{{background:#16161d url({foto.as_uri()}) center/cover no-repeat;font-family:P;position:relative}}
.sombra{{position:absolute;inset:0;background:{sombra}}}
.titulo{{position:absolute;left:70px;right:70px;top:1130px;text-align:center;color:#fff;font-weight:800;font-size:104px;line-height:1.02;
  letter-spacing:-1px;text-shadow:0 6px 30px #000a}}
.titulo span{{color:#f30c70}}
.barra{{width:140px;height:12px;border-radius:6px;background:#f30c70;margin:0 auto 34px}}
</style></head><body><div class="sombra"></div><div class="titulo"><div class="barra"></div>{seguro}</div></body></html>""", encoding="utf-8")
        png = Path(tmp) / "portada.png"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        "--window-size=1080,1920", "--virtual-time-budget=1500", f"--user-data-dir={tmp}/perfil",
                        f"--screenshot={png}", pagina.as_uri()], capture_output=True, timeout=60)
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(png), "-q:v", "2", str(salida)], check=True)
    print(f"Portada: {salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
