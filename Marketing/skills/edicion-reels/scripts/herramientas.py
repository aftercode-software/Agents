"""Shared helpers: tool discovery and SRT parsing."""

from pathlib import Path
import re
import shutil
import subprocess


def _ffmpeg(binario: str) -> str:
    for base in ("/opt/homebrew/opt/ffmpeg-full/bin", "/usr/local/opt/ffmpeg-full/bin"):
        if Path(base, binario).is_file():
            return str(Path(base, binario))
    return shutil.which(binario) or binario


FFMPEG = _ffmpeg("ffmpeg")
FFPROBE = _ffmpeg("ffprobe")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
MODELOS = ("ggml-large-v3-turbo.bin", "ggml-medium.bin", "ggml-small.bin")


def buscar_modelo(explicito: str | None = None) -> Path | None:
    if explicito:
        return Path(explicito).expanduser()
    base = Path.home() / ".cache" / "whisper"
    return next((base / m for m in MODELOS if (base / m).is_file()), None)


def tiene_libass() -> bool:
    salida = subprocess.run([FFMPEG, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return re.search(r"^\s*\S+\s+ass\s", salida, re.M) is not None


def chequear() -> int:
    filas = [
        ("ffmpeg con libass", FFMPEG if Path(FFMPEG).is_file() and tiene_libass() else "FALTA: brew install ffmpeg-full"),
        ("whisper-cli", shutil.which("whisper-cli") or "FALTA: brew install whisper-cpp"),
        ("modelo whisper", str(buscar_modelo() or "FALTA: ggml-large-v3-turbo.bin en ~/.cache/whisper")),
        ("Google Chrome", CHROME if Path(CHROME).is_file() else "FALTA: Google Chrome (renderiza las animaciones)"),
    ]
    for nombre, estado in filas:
        print(f"{nombre:20} {estado}")
    return 0 if all(not e.startswith("FALTA") for _, e in filas) else 1


def _segundos(marca: str) -> float:
    h, m, s = marca.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def leer_srt(ruta: Path) -> list[tuple[float, float, str]]:
    """Return (start, end, text) cues; tolerant of empty cues whisper.cpp emits."""
    patron = r"(\d\d:\d\d:\d\d[,.]\d+) --> (\d\d:\d\d:\d\d[,.]\d+)[^\n]*\n([^\n]*)"
    cues = []
    for inicio, fin, texto in re.findall(patron, Path(ruta).read_text(encoding="utf-8")):
        texto = texto.strip()
        if texto and "-->" not in texto and not texto.isdigit():
            cues.append((_segundos(inicio), _segundos(fin), texto))
    return cues
