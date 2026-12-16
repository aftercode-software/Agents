#!/usr/bin/env python3
"""Measure voice vs. background music in a work folder, before delivering.

  medir_mezcla.py <trabajo>

Rebuilds the voice and the ducked music exactly as montar.py mixes them (from cortado.mp4 and plan.json)
and compares them in 0.5 s windows. Target (7/12/2026): voice ~20 dB over the music while he speaks.
"""

from pathlib import Path
import array
import json
import math
import subprocess
import sys
import tempfile
import wave

sys.path.insert(0, str(Path(__file__).resolve().parent))
from herramientas import FFMPEG, FFPROBE  # noqa: E402
from montar import LIMPIEZA  # noqa: E402


def niveles(ruta: Path) -> list[float]:
    with wave.open(str(ruta)) as w:
        datos = array.array("h", w.readframes(w.getnframes()))
        paso = int(w.getframerate() * 0.5) * w.getnchannels()
    salida = []
    for i in range(0, len(datos), paso):
        tramo = datos[i:i + paso]
        rms = math.sqrt(sum(x * x for x in tramo) / max(1, len(tramo))) / 32768
        salida.append(20 * math.log10(max(rms, 1e-9)))
    return salida


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    trabajo = Path(sys.argv[1]).expanduser()
    plan = json.loads((trabajo / "plan.json").read_text(encoding="utf-8"))
    musica = plan.get("musica")
    if not musica:
        print("El plan no tiene música.")
        return 0
    cortado = trabajo / "cortado.mp4"
    dur = float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(cortado)],
                               capture_output=True, text=True, check=True).stdout)
    archivo = Path(musica["archivo"]).expanduser()
    if not archivo.is_absolute():
        archivo = trabajo / archivo
    grafo = (f"[0:a]{LIMPIEZA[plan.get('limpieza_audio', 'media')]}anull[voz];[voz]asplit[vz][sc];"
             f"[1:a]volume={musica.get('volumen_db', -2)}dB,atrim=0:{dur:.2f}[m];"
             "[m][sc]sidechaincompress=threshold=0.02:ratio=5:attack=25:release=450[md]")
    with tempfile.TemporaryDirectory() as tmp:
        voz, fondo = Path(tmp) / "voz.wav", Path(tmp) / "musica.wav"
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(cortado), "-stream_loop", "-1", "-i", str(archivo),
                        "-filter_complex", grafo, "-map", "[vz]", str(voz), "-map", "[md]", str(fondo)], check=True)
        v, m = niveles(voz), niveles(fondo)
    habla = [(a, b) for a, b in zip(v, m) if a > -35]
    pausas = [b for a, b in zip(v, m) if a < -45]
    if not habla:
        print("No se detectó voz.")
        return 1
    dif = [a - b for a, b in habla]
    print(f"Voz sobre música mientras habla: media {sum(dif) / len(dif):.1f} dB, mínimo {min(dif):.1f} dB "
          f"({len(habla)} ventanas de 0,5 s)")
    if pausas:
        print(f"Música en las pausas: {sum(pausas) / len(pausas):.1f} dBFS (voz media {sum(a for a, _ in habla) / len(habla):.1f} dBFS)")
    print("OK" if sum(dif) / len(dif) >= 18 else "Música alta: bajar volumen_db en plan.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
