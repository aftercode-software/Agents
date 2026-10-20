#!/usr/bin/env python3
"""Filtra por fecha un chat exportado de WhatsApp (.zip o .txt); no envía datos a ningún servicio.

El ZIP se lee en memoria: no se descomprime en disco salvo los adjuntos pedidos con
--extraer-adjuntos, que se guardan con nombre saneado en la carpeta indicada.
"""

import argparse
import json
import re
import sys
import zipfile
from datetime import date, datetime
from pathlib import Path

INVISIBLES = dict.fromkeys(map(ord, "‎‏‪‫‬‭‮﻿"), None)
ESPACIOS = dict.fromkeys(map(ord, "  "), " ")

# iOS: "[20/10/26, 14:32:05] Nombre: texto"; Android: "20/10/2026, 14:32 - Nombre: texto".
CABECERA = re.compile(
    r"^\[?(?P<fecha>\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}),?\s+"
    r"(?P<hora>\d{1,2}:\d{2}(?::\d{2})?)\s*(?P<ampm>[ap]\.?\s?m\.?)?\]?"
    r"\s*(?:-\s*)?(?P<resto>.*)$",
    re.IGNORECASE,
)
ADJUNTO = re.compile(
    r"<(?:adjunto|attached):\s*(?P<ios>[^>]+)>"
    r"|(?P<android>[\w\-. ]+\.\w{2,5})\s+\((?:archivo adjunto|file attached)\)",
    re.IGNORECASE,
)
OMITIDO = re.compile(r"<(?:multimedia omitido|media omitted)>|(?:imagen|video|audio|sticker|documento) omitid[oa]",
                     re.IGNORECASE)


def leer_fecha(texto):
    try:
        return date.fromisoformat(texto)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Usar fechas AAAA-MM-DD.") from exc


def leer_chat(ruta):
    """Devuelve (texto del chat, nombres de archivos dentro del ZIP o carpeta)."""
    if ruta.suffix.lower() == ".zip":
        with zipfile.ZipFile(ruta) as archivo:
            textos = [n for n in archivo.namelist() if n.lower().endswith(".txt") and not n.endswith("/")]
            if not textos:
                raise ValueError("El ZIP no contiene un .txt de chat.")
            principal = max(textos, key=lambda n: archivo.getinfo(n).file_size)
            datos = archivo.read(principal)
            nombres = [n for n in archivo.namelist() if n != principal and not n.endswith("/")]
    else:
        datos = ruta.read_bytes()
        nombres = [p.name for p in ruta.parent.iterdir() if p.is_file() and p != ruta]
    return datos.decode("utf-8-sig", errors="replace"), nombres


def detectar_orden(lineas):
    """Decide día/mes o mes/día según valores imposibles; si no hay evidencia, día/mes."""
    for linea in lineas:
        coincidencia = CABECERA.match(linea)
        if coincidencia:
            primero, segundo = (int(x) for x in re.split(r"[/.-]", coincidencia["fecha"])[:2])
            if primero > 12:
                return "dmy"
            if segundo > 12:
                return "mdy"
    return "dmy"


def convertir(fecha, hora, ampm, orden):
    a, b, anio = re.split(r"[/.-]", fecha)
    dia, mes = (int(a), int(b)) if orden == "dmy" else (int(b), int(a))
    anio = int(anio) + (2000 if len(anio) == 2 else 0)
    partes = [int(x) for x in hora.split(":")]
    horas, minutos, segundos = partes[0], partes[1], partes[2] if len(partes) > 2 else 0
    if ampm:
        tarde = ampm.lower().startswith("p")
        horas = horas % 12 + (12 if tarde else 0)
    return datetime(anio, mes, dia, horas, minutos, segundos)


def mensajes(texto, orden="auto"):
    lineas = [l.translate(INVISIBLES).translate(ESPACIOS).rstrip("\r") for l in texto.split("\n")]
    if orden == "auto":
        orden = detectar_orden(lineas)
    actual = None
    for linea in lineas:
        coincidencia = CABECERA.match(linea)
        momento = None
        if coincidencia:
            try:
                momento = convertir(coincidencia["fecha"], coincidencia["hora"], coincidencia["ampm"], orden)
            except ValueError:
                momento = None
        if momento is None:
            if actual is not None:
                actual["texto"] += "\n" + linea
            continue
        if actual is not None:
            yield actual
        resto = coincidencia["resto"]
        autor, separador, cuerpo = resto.partition(": ")
        if not separador:
            autor, cuerpo = None, resto  # aviso del sistema: cifrado, cambios de grupo, etc.
        actual = {"fecha": momento.isoformat(sep=" "), "autor": autor, "texto": cuerpo}
    if actual is not None:
        yield actual


def anotar(mensaje):
    texto = mensaje["texto"]
    adjuntos = [(m["ios"] or m["android"]).strip() for m in ADJUNTO.finditer(texto)]
    mensaje["adjuntos"] = adjuntos
    mensaje["multimedia_omitida"] = bool(OMITIDO.search(texto))
    return mensaje


def filtrar(texto, desde, hasta, orden="auto"):
    """Mensajes con fecha local del chat entre desde y hasta, ambos inclusive."""
    resultado = []
    for mensaje in mensajes(texto, orden):
        dia = date.fromisoformat(mensaje["fecha"][:10])
        if desde <= dia <= hasta:
            resultado.append(anotar(mensaje))
    return resultado


def nombre_seguro(nombre):
    base = Path(nombre.replace("\\", "/")).name
    return re.sub(r"[^\w\-. ]", "_", base).lstrip(".") or "adjunto"


def extraer_adjuntos(ruta_zip, nombres, destino):
    destino.mkdir(parents=True, exist_ok=True)
    extraidos, faltantes = [], []
    with zipfile.ZipFile(ruta_zip) as archivo:
        por_base = {Path(n).name: n for n in archivo.namelist() if not n.endswith("/")}
        for nombre in dict.fromkeys(nombres):
            interno = por_base.get(Path(nombre).name)
            if interno is None:
                faltantes.append(nombre)
                continue
            salida = destino / nombre_seguro(interno)
            salida.write_bytes(archivo.read(interno))
            extraidos.append(str(salida))
    return extraidos, faltantes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chat", type=Path, help="Exportación .zip o el .txt del chat")
    parser.add_argument("--desde", type=leer_fecha, required=True, help="Primer día, AAAA-MM-DD (inclusive)")
    parser.add_argument("--hasta", type=leer_fecha, required=True, help="Último día, AAAA-MM-DD (inclusive)")
    parser.add_argument("--orden-fecha", choices=("auto", "dmy", "mdy"), default="auto")
    parser.add_argument("--formato", choices=("texto", "json"), default="texto")
    parser.add_argument("--extraer-adjuntos", type=Path, metavar="CARPETA",
                        help="Guardar los adjuntos del período (solo para .zip) en una carpeta nueva")
    args = parser.parse_args()
    if args.desde > args.hasta:
        parser.error("--desde no puede ser posterior a --hasta.")

    try:
        texto, archivos = leer_chat(args.chat)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    seleccion = filtrar(texto, args.desde, args.hasta, args.orden_fecha)
    adjuntos = [a for m in seleccion for a in m["adjuntos"]]
    resumen = {
        "chat": args.chat.name,
        "desde": args.desde.isoformat(),
        "hasta": args.hasta.isoformat(),
        "mensajes": len(seleccion),
        "autores": sorted({m["autor"] for m in seleccion if m["autor"]}),
        "adjuntos": adjuntos,
        "adjuntos_no_incluidos": [a for a in adjuntos if Path(a).name not in {Path(n).name for n in archivos}],
        "multimedia_omitida": sum(m["multimedia_omitida"] for m in seleccion),
    }
    if args.extraer_adjuntos:
        if args.chat.suffix.lower() != ".zip":
            parser.error("--extraer-adjuntos requiere el .zip exportado.")
        resumen["extraidos"], _ = extraer_adjuntos(args.chat, adjuntos, args.extraer_adjuntos)

    if args.formato == "json":
        json.dump({"resumen": resumen, "mensajes": seleccion}, sys.stdout, ensure_ascii=False, indent=2)
        print()
        return 0
    for mensaje in seleccion:
        print(f"[{mensaje['fecha']}] {mensaje['autor'] or '(sistema)'}: {mensaje['texto']}")
    print("\n--- Resumen ---")
    for clave, valor in resumen.items():
        print(f"{clave}: {valor}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
