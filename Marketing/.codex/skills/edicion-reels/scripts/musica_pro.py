#!/usr/bin/env python3
"""Fondo musical con calidad de producción (estéreo, capas, sidechain, delay y reverb). Sintetizado acá: sin derechos de terceros.

  musica_pro.py <estilo> [--duracion 45] [--salida archivo.wav] [--semilla 1]
  musica_pro.py --lista

Necesita numpy y scipy (venv en ~/.cache/aftercode-reels/venv). Sale un WAV estéreo 48 kHz a -20 LUFS en
~/Movies/Aftercode/musica/. Estilo de referencia aprobado: EDM "fashion tech" suave (tecnológico, prolijo, que enganche).
"""

from pathlib import Path
import argparse
import subprocess
import sys
import tempfile

import numpy as np
from scipy import signal
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from herramientas import FFMPEG  # noqa: E402

SR = 48000
DESTINO = Path.home() / "Movies" / "Aftercode" / "musica"

# acordes como notas MIDI (voicing medio), bajo = fundamental; motivo = grados de la escala sobre el acorde
ESTILOS = {
    "fashion_tech": dict(bpm=120, acordes=[[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 66]],
                         bajos=[45, 41, 36, 43], escala=[57, 59, 60, 62, 64, 67, 69, 71, 72, 74, 76],
                         kick=0.85, brillo=4200, nota="EDM fashion/tech suave, 120 bpm, La menor ascendente (ref. aprobada)"),
    "fashion_noche": dict(bpm=118, acordes=[[50, 53, 57, 60], [46, 50, 53, 57], [53, 57, 60, 64], [48, 52, 55, 59]],
                          bajos=[38, 34, 41, 36], escala=[50, 52, 53, 55, 57, 60, 62, 64, 65, 67, 69],
                          kick=0.75, brillo=3600, nota="misma familia, más oscura y elegante (Re menor)"),
    "fashion_luz": dict(bpm=122, acordes=[[55, 59, 62, 66], [52, 55, 59, 62], [48, 52, 55, 59], [50, 54, 57, 60]],
                        bajos=[43, 40, 36, 38], escala=[55, 57, 59, 62, 64, 66, 67, 69, 71, 74, 76],
                        kick=0.85, brillo=4600, nota="misma familia, más luminosa (Sol mayor)"),
}


def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def lp(x, fc, orden=2):
    b, a = signal.butter(orden, min(fc, SR / 2 - 100) / (SR / 2), "low")
    return signal.lfilter(b, a, x, axis=0)


def hp(x, fc, orden=2):
    b, a = signal.butter(orden, fc / (SR / 2), "high")
    return signal.lfilter(b, a, x, axis=0)


def bp(x, f1, f2):
    b, a = signal.butter(2, [f1 / (SR / 2), f2 / (SR / 2)], "band")
    return signal.lfilter(b, a, x, axis=0)


def reverb_ir(seg=2.2, rng=None):
    n = int(seg * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)) * np.exp(-t / (seg / 6.5))[:, None]
    ir = lp(ir, 6500)
    ir[: int(0.012 * SR)] = 0           # pre-delay
    return ir / np.sqrt((ir ** 2).sum(0))


def convolver(x, ir):
    return np.stack([signal.fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in range(2)], 1)


def sintetizar(e, dur, semilla=1):
    rng = np.random.default_rng(semilla)
    N = int(dur * SR)
    beat = 60 / e["bpm"]
    bar = 4 * beat
    sem = beat / 4
    t_all = np.arange(N) / SR
    seco = np.zeros((N, 2)); envio = np.zeros((N, 2)); delay_in = np.zeros((N, 2))
    nbars = int(np.ceil(dur / bar))
    INTRO = 2                                   # compases sin bombo

    def poner(buf, t0, sig, pan=0.0, gan=1.0):
        i = int(t0 * SR)
        if i >= N:
            return
        sig = sig[: N - i]
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        if sig.ndim == 1:
            buf[i:i + len(sig), 0] += sig * l * gan * 1.414
            buf[i:i + len(sig), 1] += sig * r * gan * 1.414
        else:
            buf[i:i + len(sig)] += sig * gan

    # sidechain: todo menos bombo/hats "respira" con el bombo
    sc = np.ones(N)
    for b in range(INTRO * 4, nbars * 4):
        i = int(b * beat * SR)
        k = np.arange(min(int(beat * SR), N - i)) / SR if i < N else np.array([])
        if len(k):
            sc[i:i + len(k)] = np.minimum(sc[i:i + len(k)], 1 - 0.6 * np.exp(-k / 0.11))

    # 1) pad supersaw estéreo, filtro que abre en la intro
    pad = np.zeros((N, 2))
    for c in range(nbars):
        acorde = e["acordes"][c % 4]
        n = int(bar * SR) + int(0.3 * SR)
        t = np.arange(n) / SR
        env = np.minimum(1, t / 0.35) * np.where(t > bar, np.exp(-(t - bar) / 0.12), 1)
        v = np.zeros((n, 2))
        for nota in acorde:
            for d in np.linspace(-0.14, 0.14, 7):
                f = hz(nota) * 2 ** (d / 12)
                ph = rng.random()
                saw = 2 * ((f * t + ph) % 1) - 1
                pan = d / 0.14 * 0.8
                v[:, 0] += saw * (1 - pan) * 0.5; v[:, 1] += saw * (1 + pan) * 0.5
        v *= env[:, None] / (len(acorde) * 7)
        poner(pad, c * bar, v)
    corte = np.interp(t_all, [0, INTRO * bar, INTRO * bar + 0.01, dur], [900, 3000, 4200, 4800])
    # filtro variable por bloques (abre en la intro)
    out = np.zeros_like(pad); blk = 4800
    zi = None
    for s in range(0, N, blk):
        b, a = signal.butter(2, corte[s] / (SR / 2), "low")
        if zi is None:
            zi = np.zeros((max(len(a), len(b)) - 1, 2))
        out[s:s + blk], zi = signal.lfilter(b, a, pad[s:s + blk], axis=0, zi=zi)
    pad = out * sc[:, None] * 0.55
    seco += pad; envio += pad * 0.5

    # 2) pluck: arpegio en semicorcheas + motivo, aditivo con brillo que decae, al delay
    def pluck(f, largo=0.32, brillo=1.0):
        n = int(largo * SR); t = np.arange(n) / SR
        s = np.zeros(n)
        for k in range(1, 14):
            if f * k > 16000:
                break
            s += (1 / k) * np.exp(-t * (6 + k * 2.2 / brillo)) * np.sin(2 * np.pi * f * k * t + k)
        return s * np.minimum(1, t / 0.003)
    patron = [0, 2, 1, 3, 2, 1, 3, 2, 0, 3, 1, 2, 3, 1, 2, 0]
    for c in range(nbars):
        acorde = e["acordes"][c % 4]
        tonos = [acorde[0] + 12, acorde[1] + 12, acorde[2] + 12, acorde[3] + 12]
        for k in range(16):
            vel = 0.55 + 0.45 * (k % 4 == 0) + 0.15 * (k % 2 == 0)
            if c < INTRO and k % 2:
                continue
            p = pluck(hz(tonos[patron[k]]), brillo=0.6 + 0.4 * (c >= INTRO))
            poner(delay_in, c * bar + k * sem, p, pan=0.35 * np.sin(k * 1.7), gan=0.085 * vel)
    # motivo (gancho) cada 2 compases a partir del compás 4: notas largas tipo campana
    motivo = [(0, 8, 2), (1.5, 7, 1), (2.5, 6, 1), (3, 4, 2), (6, 5, 1), (6.5, 6, 1.5)]
    for c in range(INTRO + 2, nbars, 2):
        for (tb, grado, lar) in motivo:
            f = hz(e["escala"][grado] + 12)
            n = int((lar * beat + 0.6) * SR); t = np.arange(n) / SR
            s = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3)
                 + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 6)) * np.exp(-t * 1.6) * np.minimum(1, t / 0.004)
            poner(delay_in, c * bar + tb * beat, s, pan=0.15, gan=0.06)
    # delay ping-pong a 3/16
    d = int(3 * sem * SR); dl = delay_in.copy()
    eco = np.zeros_like(delay_in); fb = 0.38
    src = delay_in.copy()
    for rep in range(1, 6):
        g = fb ** rep
        desp = d * rep
        if desp >= N:
            break
        canal = rep % 2
        eco[desp:, canal] += lp(src[:-desp].mean(1), 3500) * g
    plucks = (dl + eco) * sc[:, None]
    seco += plucks; envio += plucks * 0.35

    # 3) bajo: sub en corcheas a contratiempo (house), con un poco de saturación
    for c in range(INTRO, nbars):
        f = hz(e["bajos"][c % 4])
        for k in range(4):
            n = int(beat * 0.48 * SR); t = np.arange(n) / SR
            s = np.tanh(1.6 * np.sin(2 * np.pi * f * t)) * np.minimum(1, t / 0.006) * np.exp(-t * 3.5)
            poner(seco, c * bar + k * beat + beat / 2, s, gan=0.085)

    # 4) batería suave
    def kick():
        n = int(0.32 * SR); t = np.arange(n) / SR
        fr = 46 + 90 * np.exp(-t * 38)
        s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 9)
        return lp(s + 0.15 * np.exp(-t * 400) * rng.standard_normal(n), 3500)
    def clap():
        n = int(0.35 * SR); t = np.arange(n) / SR
        ruido = rng.standard_normal(n)
        env = np.zeros(n)
        for off in (0, 0.009, 0.019):
            tt = np.clip(t - off, 0, None)
            env += (t >= off) * np.exp(-tt * 60)
        env += (t >= 0.028) * np.exp(-np.clip(t - 0.028, 0, None) * 14) * 0.6
        return bp(ruido * env, 900, 3200)
    def hat(abierto=False):
        n = int((0.18 if abierto else 0.05) * SR); t = np.arange(n) / SR
        return hp(rng.standard_normal(n), 7000) * np.exp(-t * (22 if abierto else 90))
    K, CL = kick(), clap()
    for c in range(INTRO, nbars):
        for k in range(4):
            poner(seco, c * bar + k * beat, K, gan=0.26 * e["kick"])
            poner(seco, c * bar + k * beat + beat / 2, hat(True), pan=0.2, gan=0.04)
        for k in (1, 3):
            poner(seco, c * bar + k * beat, CL, pan=-0.05, gan=0.065)
            poner(envio, c * bar + k * beat, CL, gan=0.06)
        for k in range(16):
            swing = 0.012 if k % 2 else 0
            poner(seco, c * bar + k * sem + swing, hat(), pan=-0.3, gan=0.014 * (1.4 if k % 4 == 2 else 1))
    # riser suave antes de que entre el bombo
    n = int(bar * SR); t = np.arange(n) / SR
    riser = hp(rng.standard_normal(n), 2500) * (t / bar) ** 2.5 * 0.05
    poner(envio, (INTRO - 1) * bar, riser)
    poner(seco, (INTRO - 1) * bar, riser * 0.6)

    # reverb + master
    mezcla = seco + convolver(envio, reverb_ir(2.4, rng)) * 0.55
    mezcla = hp(mezcla, 28)
    mezcla = lp(mezcla, e["brillo"] * 3, 1)   # suaviza el agudo, sin opacar
    mezcla = np.tanh(mezcla * 1.6) / 1.6
    fade = np.minimum(1, t_all / 0.8)[:, None]
    return mezcla * fade / (np.abs(mezcla).max() or 1) * 0.9


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("estilo", nargs="?", choices=sorted(ESTILOS))
    parser.add_argument("--duracion", type=float, default=45)
    parser.add_argument("--salida", type=Path)
    parser.add_argument("--semilla", type=int, default=1)
    parser.add_argument("--lista", action="store_true")
    args = parser.parse_args()
    if args.lista or not args.estilo:
        for nombre, e in ESTILOS.items():
            print(f"{nombre:14} {e['bpm']:>3} bpm  {e['nota']}")
        return 0
    salida = args.salida or DESTINO / f"{args.estilo}.wav"
    salida.parent.mkdir(parents=True, exist_ok=True)
    audio = sintetizar(ESTILOS[args.estilo], args.duracion, args.semilla)
    with tempfile.TemporaryDirectory() as tmp:
        crudo = Path(tmp) / "crudo.wav"
        wavfile.write(crudo, SR, (audio * 32767).astype(np.int16))
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(crudo), "-af", "loudnorm=I=-20:TP=-1.5",
                        "-ar", "48000", "-ac", "2", str(salida)], check=True)
    print(salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
