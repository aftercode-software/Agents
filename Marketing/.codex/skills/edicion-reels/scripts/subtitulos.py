"""Build Aftercode-style ASS subtitles (white pill, magenta keywords) from word timestamps."""

import re

MAGENTA = "&H700CF3&"
OSCURO = "&H1D1616&"

ESTILOS = {
    # Approved 17/11/2026: white pill, dark text, magenta keywords.
    "pastilla": "Style: Sub,Poppins ExtraBold,74,&H001D1616,&H001D1616,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,3,16,0,2,90,150,540,1",
    "borde": "Style: Sub,Poppins ExtraBold,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,7,3,2,90,150,520,1",
}
COLOR_BASE = {"pastilla": OSCURO, "borde": "&HFFFFFF&"}


def tiempo_ass(segundos: float) -> str:
    cs = round(max(0.0, segundos) * 100)
    h, resto = divmod(cs, 360000)
    m, resto = divmod(resto, 6000)
    s, c = divmod(resto, 100)
    return f"{h}:{m:02d}:{s:02d}.{c:02d}"


def normalizar(palabra: str) -> str:
    return re.sub(r"[^\wáéíóúüñ]", "", palabra.lower())


def agrupar(palabras: list, maximo: int = 3) -> list[list]:
    """Group words into chunks of up to `maximo`, breaking after punctuation."""
    bloques, actual = [], []
    for i, palabra in enumerate(palabras):
        actual.append(palabra)
        siguiente = palabras[i + 1] if i + 1 < len(palabras) else None
        # Optional 4th field = piece index: never let a chunk span two cuts.
        otra_pieza = siguiente is not None and len(palabra) > 3 and len(siguiente) > 3 and siguiente[3] != palabra[3]
        if len(actual) >= maximo or re.search(r"[.,?!:;]$", palabra[2]) or otra_pieza:
            bloques.append(actual)
            actual = []
    if actual:
        bloques.append(actual)
    # A chunk shown for a blink can't be read: merge it with the next one (same cut, max 5 words).
    unidos = []
    for grupo in bloques:
        if unidos:
            previo = unidos[-1]
            corto = previo[-1][1] - previo[0][0] < 0.35
            misma = len(previo[-1]) < 4 or len(grupo[0]) < 4 or previo[-1][3] == grupo[0][3]
            if corto and misma and len(previo) + len(grupo) <= 5:
                unidos[-1] = previo + grupo
                continue
        unidos.append(grupo)
    return unidos


def corregir(palabras: list, correcciones: dict) -> list:
    return [[p[0], p[1], correcciones.get(p[2], p[2]), *p[3:]] for p in palabras]


def reemplazar(palabras: list, reemplazos: list) -> list:
    """Replace the words whose start falls in [desde, hasta] with `texto`, spread over the same time span."""
    salida = [list(p) for p in palabras]
    for r in reemplazos:
        dentro = [p for p in salida if r["desde"] <= p[0] <= r["hasta"]]
        if not dentro:
            continue
        inicio, fin = dentro[0][0], dentro[-1][1]
        nuevas = r["texto"].split()
        paso = (fin - inicio) / len(nuevas)
        resto = [p for p in salida if p not in dentro]
        resto += [[inicio + i * paso, inicio + (i + 1) * paso, t] for i, t in enumerate(nuevas)]
        salida = sorted(resto, key=lambda p: p[0])
    return salida


def eventos(palabras: list, claves: set, estilo: str = "pastilla", maximo: int = 3) -> list[str]:
    base = COLOR_BASE[estilo]
    claves = {normalizar(c) for c in claves}
    grupos = agrupar(palabras, maximo)
    lineas = []
    for i, grupo in enumerate(grupos):
        inicio = grupo[0][0]
        siguiente = grupos[i + 1][0][0] if i + 1 < len(grupos) else None
        misma_pieza = i + 1 < len(grupos) and (len(grupo[-1]) < 4 or grupos[i + 1][0][3:4] == grupo[-1][3:4])
        fin = siguiente if siguiente is not None and misma_pieza and siguiente - grupo[-1][1] < 0.6 else grupo[-1][1] + 0.15
        if siguiente is not None:
            fin = min(fin, siguiente)  # never overlap the next subtitle
        if len(grupo[-1]) > 4:
            fin = min(fin, grupo[-1][4])  # never spill over the cut into the next take
        texto = " ".join(
            f"{{\\c{MAGENTA}}}{t.upper()}{{\\c{base}}}" if normalizar(t) in claves else t.upper()
            for t in (p[2] for p in grupo))
        lineas.append(f"Dialogue: 1,{tiempo_ass(inicio)},{tiempo_ass(fin)},Sub,,0,0,0,,"
                      f"{{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}}{texto}")
    return lineas


def documento(lineas: list[str], estilo: str = "pastilla") -> str:
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{ESTILOS[estilo]}
Style: Placa,Poppins ExtraBold,10,&H001D1616,&H001D1616,&H001D1616,&H001D1616,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: PlacaTexto,Poppins ExtraBold,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(lineas) + "\n"
