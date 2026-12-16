#!/usr/bin/env python3
"""Generate royalty-free background beds for reels (synthesized here, so no copyright issues).

  musica.py <estilo> [--duracion 60] [--salida archivo.wav]
  musica.py --lista
Outputs a stereo 48 kHz WAV normalised to -20 LUFS in ~/Movies/Aftercode/musica/.
"""

from pathlib import Path
import argparse
import math
import random
import struct
import subprocess
import sys
import tempfile
import wave

sys.path.insert(0, str(Path(__file__).resolve().parent))
from herramientas import FFMPEG  # noqa: E402

SR = 44100
DESTINO = Path.home() / "Movies" / "Aftercode" / "musica"

# bpm, chord progression (MIDI notes), and which layers play.
ESTILOS = {
    "lofi": dict(bpm=84, acordes=[[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], pad=1, arpegio="corcheas", bombo="1y3", hat=1, tono="calido",
                 nota="Tranquilo, cálido. Acordes La menor, Fa, Do, Sol."),
    "ambiente": dict(bpm=70, acordes=[[50, 54, 57, 61], [47, 50, 54, 57], [43, 47, 50, 54], [45, 49, 52, 55]], pad=1.4, arpegio="negras_alto", bombo="", hat=0, tono="brillante",
                     nota="Sin batería, flotante. Bueno para videos de proceso."),
    "corporativo": dict(bpm=110, acordes=[[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]], pad=0.7, arpegio="corcheas_brillante", bombo="negras", hat=1, tono="brillante",
                        nota="Positivo y con empuje, tipo tecnología."),
    "chill_house": dict(bpm=116, acordes=[[53, 56, 60], [49, 53, 56], [56, 60, 63], [51, 55, 58]], pad=0.6, arpegio="contratiempo", bombo="negras", hat=2, tono="calido",
                        nota="Ritmo suave de cuatro tiempos, moderno."),
    "piano": dict(bpm=76, acordes=[[52, 55, 59], [48, 52, 55], [55, 59, 62], [50, 54, 57]], pad=0.5, arpegio="piano", bombo="", hat=0, tono="piano",
                  nota="Piano íntimo, ideal para casos e historias."),
    "pop_alegre": dict(bpm=120, acordes=[[60, 64, 67], [65, 69, 72], [67, 71, 74], [65, 69, 72]], pad=0.35, arpegio="marimba", bombo="negras", hat=0, tono="marimba",
                       alegre=dict(palmas=True, shaker=True, bajo=[0, 6, 8, 14], swing=0.0, melodia=False),
                       nota="Alegre y saltarín: marimba sincopada, palmas y bajo. Do, Fa, Sol, Fa."),
    "hiphop_simpatico": dict(bpm=94, acordes=[[65, 69, 72, 76], [67, 71, 74, 77], [64, 67, 71, 74], [62, 65, 69, 72]], pad=0.3, arpegio="marimba", bombo="1y3", hat=0, tono="marimba",
                             alegre=dict(palmas=True, shaker=True, bajo=[0, 3, 8, 11], swing=0.33, melodia=True),
                             nota="Simpático con swing, chasquidos y melodía juguetona. Fa maj7, Sol7, Mi m7, Re m7."),
    "tech_claro": dict(bpm=104, acordes=[[48, 52, 55], [55, 59, 62], [53, 57, 60], [55, 59, 62]], pad=0.8, arpegio="semicorcheas", bombo="1y3", hat=1, tono="brillante",
                       nota="Variante de tech en tono mayor (Do, Sol, Fa, Sol), un poco más luminosa."),
    "tech_suave": dict(bpm=96, acordes=[[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]], pad=0.9, arpegio="semicorcheas", bombo="1y3", hat=1, tono="brillante",
                       nota="Variante de tech más relajada (Re m, Si b, Fa, Do)."),
    "pulso": dict(bpm=112, acordes=[[52, 56, 59], [49, 52, 56], [45, 49, 52], [47, 51, 54]], pad=0.7, arpegio="semicorcheas", bombo="negras", hat=1, tono="marimba",
                  nota="Pulso moderno en Mi mayor, arpegio de marimba rápido y bombo en negras. Energía sin ser fuerte."),
    "amanecer": dict(bpm=98, acordes=[[55, 59, 62, 66], [52, 55, 59, 62], [48, 52, 55, 59], [50, 54, 57, 60]], pad=0.9, arpegio="semicorcheas", bombo="1y3", hat=1, tono="piano",
                     nota="Luminoso y optimista, arpegio tipo piano en Sol maj7. Para cierres y mensajes positivos."),
    "nocturno": dict(bpm=104, acordes=[[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]], pad=0.8, arpegio="corcheas_brillante", bombo="1y3", hat=2, tono="brillante",
                     nota="Electrónico suave, más grave y elegante. Para videos de opinión."),
    "tech": dict(bpm=100, acordes=[[55, 58, 62], [51, 55, 58], [53, 57, 60], [50, 53, 57]], pad=0.8, arpegio="semicorcheas", bombo="1y3", hat=1, tono="brillante",
                 nota="Arpegio rápido y sutil, sensación de sistema funcionando."),
}


def hz(nota: int) -> float:
    return 440 * 2 ** ((nota - 69) / 12)


def sintetizar(estilo: dict, duracion: float) -> list[float]:
    random.seed(7)
    n = int(SR * duracion)
    buf = [0.0] * n
    beat = 60 / estilo["bpm"]
    compas = 4 * beat

    def sumar(t0: float, dur: float, fn) -> None:
        i0 = int(t0 * SR)
        for i in range(max(0, i0), min(n, i0 + int(dur * SR))):
            buf[i] += fn((i - i0) / SR)

    def tono(f: float, t: float) -> float:
        base = math.sin(2 * math.pi * f * t)
        if estilo["tono"] == "brillante":
            return base + 0.3 * math.sin(4 * math.pi * f * t) + 0.12 * math.sin(6 * math.pi * f * t)
        if estilo["tono"] == "marimba":
            return base + 0.35 * math.sin(8 * math.pi * f * t) * math.exp(-t * 25)
        if estilo["tono"] == "piano":
            return base + 0.5 * math.sin(4 * math.pi * f * t) * math.exp(-t * 3) + 0.2 * math.sin(6 * math.pi * f * t) * math.exp(-t * 5)
        return base + 0.2 * math.sin(4 * math.pi * f * t)

    for c in range(int(duracion / compas) + 1):
        t0 = c * compas
        acorde = estilo["acordes"][c % len(estilo["acordes"])]
        if estilo["pad"]:
            largo = compas + 0.6
            for m in acorde:
                f = hz(m - 12)
                sumar(t0, largo, lambda t, f=f: 0.045 * estilo["pad"] * min(1, t / 0.7) * min(1, (largo - t) / 0.7)
                      * (math.sin(2 * math.pi * f * t) + 0.2 * math.sin(4 * math.pi * f * t + 0.3 * math.sin(2 * math.pi * 0.2 * t))))
        modo = estilo["arpegio"]
        notas = [m + 12 for m in acorde]
        if modo in ("corcheas", "corcheas_brillante"):
            for k in range(8):
                f = hz(notas[k % len(notas)] + (12 if modo == "corcheas_brillante" and k % 4 == 3 else 0))
                sumar(t0 + k * beat / 2, 0.8, lambda t, f=f: 0.032 * math.exp(-t * 6) * tono(f, t))
        elif modo == "semicorcheas":
            for k in range(16):
                f = hz(notas[(k * 2) % len(notas)] + (12 if k % 8 >= 4 else 0))
                sumar(t0 + k * beat / 4, 0.35, lambda t, f=f: 0.022 * math.exp(-t * 12) * tono(f, t))
        elif modo == "negras_alto":
            for k in range(4):
                f = hz(notas[k % len(notas)] + 12)
                sumar(t0 + k * beat, 1.6, lambda t, f=f: 0.018 * math.exp(-t * 2) * tono(f, t))
        elif modo == "contratiempo":
            for k in range(4):
                for m in acorde:
                    f = hz(m)
                    sumar(t0 + (k + 0.5) * beat, 0.3, lambda t, f=f: 0.022 * math.exp(-t * 9) * tono(f, t))
        elif modo == "marimba":
            sw = estilo.get("alegre", {}).get("swing", 0.0)
            semi = lambda k: (k + (sw if k % 2 else 0)) * beat / 4
            for j, k in enumerate([0, 3, 6, 8, 10, 12, 14]):
                f = hz(notas[j % len(notas)] + (12 if j in (3, 6) else 0))
                sumar(t0 + semi(k), 0.5, lambda t, f=f: 0.03 * math.exp(-t * 10) * tono(f, t))
        elif modo == "piano":
            for k, m in enumerate([acorde[0], acorde[2], acorde[1] + 12, acorde[2], acorde[0] + 12, acorde[2], acorde[1] + 12, acorde[2]]):
                f = hz(m)
                sumar(t0 + k * beat / 2, 1.8, lambda t, f=f: 0.04 * math.exp(-t * 2.2) * tono(f, t))
        alegre = estilo.get("alegre")
        if alegre:
            sw = alegre["swing"]
            semi = lambda k: (k + (sw if k % 2 else 0)) * beat / 4
            raiz = hz(acorde[0] - 24)
            for k in alegre["bajo"]:
                sumar(t0 + semi(k), 0.28, lambda t, f=raiz: 0.09 * math.exp(-t * 7) * (math.sin(2 * math.pi * f * t) + 0.3 * math.sin(4 * math.pi * f * t)))
            if alegre["palmas"]:
                for b in (1, 3):
                    for d in (0, 0.012, 0.025):  # three close slaps = clap/snap
                        sumar(t0 + b * beat + d, 0.12, lambda t: 0.025 * math.exp(-t * 35) * (random.random() * 2 - 1))
            if alegre["shaker"]:
                for k in range(16):
                    sumar(t0 + semi(k), 0.06, lambda t, k=k: (0.007 if k % 2 else 0.0035) * math.exp(-t * 60) * (random.random() * 2 - 1))
            if alegre["melodia"] and c % 2 == 1:
                penta = [0, 2, 4, 7, 9]
                motivo = [(0, 2), (2, 4), (4, 3), (6, 4), (10, 2), (12, 1)]
                for k, g in motivo:
                    f = hz(60 + 12 + penta[g])
                    sumar(t0 + semi(k), 0.3, lambda t, f=f: 0.022 * math.exp(-t * 8) * math.sin(2 * math.pi * f * t))
        golpes = {"1y3": (0, 2), "negras": (0, 1, 2, 3)}.get(estilo["bombo"], ())
        for b in golpes:
            sumar(t0 + b * beat, 0.35, lambda t: 0.15 * math.exp(-t * 12) * math.sin(2 * math.pi * (52 + 60 * math.exp(-t * 30)) * t))
        if estilo["hat"]:
            pasos = 8 if estilo["hat"] == 1 else 4
            for k in range(pasos):
                desfase = 0.5 if pasos == 8 else 0.5
                sumar(t0 + (k + desfase) * compas / pasos, 0.05, lambda t: 0.011 * math.exp(-t * 80) * (random.random() * 2 - 1))
    pico = max(abs(x) for x in buf) or 1
    return [0.9 * x / pico for x in buf]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("estilo", nargs="?", choices=sorted(ESTILOS))
    parser.add_argument("--duracion", type=float, default=60)
    parser.add_argument("--salida", type=Path)
    parser.add_argument("--lista", action="store_true")
    args = parser.parse_args()
    if args.lista or not args.estilo:
        for nombre, e in ESTILOS.items():
            print(f"{nombre:12} {e['bpm']:>3} bpm  {e['nota']}")
        return 0
    salida = args.salida or DESTINO / f"{args.estilo}.wav"
    salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        crudo = Path(tmp) / "crudo.wav"
        with wave.open(str(crudo), "w") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(b"".join(struct.pack("<h", int(32767 * x)) for x in sintetizar(ESTILOS[args.estilo], args.duracion)))
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(crudo), "-af",
                        "lowpass=f=5000,aecho=0.8:0.6:60|120:0.25|0.15,afade=t=in:d=1.5,loudnorm=I=-20",
                        "-ar", "48000", "-ac", "2", str(salida)], check=True)
    print(salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
