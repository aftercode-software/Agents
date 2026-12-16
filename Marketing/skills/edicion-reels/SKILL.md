---
name: edicion-reels
description: "Editar los videos a cámara de Matías para TikTok y Reels con el estilo aprobado de Aftercode: corta pausas y retomas, alterna planos a cámara con partes en voz en off cubiertas por animaciones HTML/CSS sincronizadas palabra por palabra, subtítulos en pastilla blanca con palabras clave en magenta y audio a -14 LUFS. Usar cuando Matías pase un video crudo (por AirDrop, en Descargas) para editar, pida cambios a una edición o quiera rehacer animaciones o subtítulos."
---

# Edición de reels Aftercode

Edita en la Mac de Matías, con herramientas locales y gratis. Parte del agente `Marketing/`: el guion viene de `Marketing/contenido/semanas/.../guiones/` y el estilo está en `references/estilo-edicion.md` (aprobado por Matías; leerlo siempre antes de animar).

## Reglas

- Los videos y los cuadros se trabajan en `~/Movies/Aftercode/<fecha>-<nombre>/`, nunca dentro del repo. El final se copia al Escritorio.
- **No desenfocar ni tapar el fondo** salvo que se vean datos de clientes o Brain; en ese caso, preguntar antes.
- Partes a cámara limpias: solo subtítulos, sin recuadros ni títulos sobre la cabeza.
- Respetar lo que dijo Matías: no reordenar frases ni cortar ideas sin avisar. Las correcciones de subtítulos son de ortografía y voseo.
- **Retomas: siempre va la última toma.** Si repitió una frase o un bloque, la buena es la última, aunque la anterior parezca completa.
- **Nunca mostrar a Matías leyendo.** `preparar.py` corre `mirada.py` (Apple Vision) y deja `mirada.json` con los tramos en que mira abajo; `montar.py` recorta esos tramos de las piezas a cámara si caen en silencio y, si está hablando, los cubre con la placa del título (`placa` en `plan.json`). Revisar con `montar.py plan.json --mirada` y, si una pieza a cámara queda muy cubierta, pasarla a OFF.
- Whisper inventa frases en silencios ("Gracias por ver el video", "CC por …"): suelen ser momentos en que Matías estaba leyendo. No usarlos.
- Antes de instalar algo, pedir confirmación.
- **Drive:** nunca subir, crear, mover ni borrar nada sin permiso explícito de Matías; solo los videos finales que él autorizó (ver paso 9).

## Flujo

1. **Herramientas:** `python3 scripts/preparar.py --check`. Si falta algo, indicar el comando y pedir OK.
2. **Material:** el video crudo (suele estar en `~/Downloads`, nombre `IMG_xxxx.MOV`) y qué guion es. Leer el guion para saber qué bloques van a CÁMARA y cuáles a OFF.
3. **Preparar:** `python3 scripts/preparar.py <video> --nombre <slug>`. Crea la carpeta de trabajo, copia fuentes y plantillas a `graficos/`, transcribe, deja `bloques.json` con cada bloque hablado (inicio, fin, texto, palabras) y `mirada.json`. Revisar retomas comparando cada bloque con el guion: si algo se dijo dos veces, va **la última** toma.
4. **Plan:** escribir `plan.json` (formato en `references/plan.md`): piezas `cam` y `anim` en orden, zoom alternado en las de cámara, correcciones y palabras clave de subtítulos. Las partes OFF de 8 a 10 s como máximo seguidas; empezar y terminar a cámara.
5. **Tiempos:** `python3 scripts/montar.py <trabajo>/plan.json --tiempos` da cada palabra con su segundo dentro de cada animación y cuánto dura cada una.
6. **Animaciones:** por cada carpeta `frames` del plan, escribir un HTML en `graficos/` partiendo de `assets/plantilla_anim.html` y de los ejemplos aprobados (`assets/ejemplo_presupuesto.html`, `assets/ejemplo_proceso.html`, este último con diagrama y cámara que se desliza). Cada elemento entra en el segundo de la palabra que lo nombra. Cumplir el checklist de `references/estilo-edicion.md`.
7. **Render:** `python3 scripts/render_anim.py <trabajo>/graficos/<nombre>.html <duración> --muestra`. Mirar `muestra_<nombre>.jpg`; si algo se pisa o se sale, revisar ese cuadro a tamaño real antes de corregir (las miniaturas engañan).
8. **Montar:** `python3 scripts/montar.py <trabajo>/plan.json`. Mirar `revision.jpg`: subtítulos legibles, nada tapado por la interfaz de TikTok, ritmo correcto. Para corregir solo subtítulos: `--solo-subtitulos`.
8b. **Portada:** `python3 scripts/portada.py <trabajo>/plan.json --salida <tanda>/portadas/NN-slug.jpg`. **Sin la cara de Matías** (su preferencia): fondo = un cuadro de la primera animación (al 70%, ajustable con `--cuadro`), oscurecido, y el título de `placa` dentro del área 3:4 que muestra la grilla de TikTok. `--fondo camara` usa una foto suya solo si él lo pide.
9. **Entregar:** los videos terminados se guardan por tandas de 7, con la fecha de grabación:
   - Local: `~/aftercode/Marketing/Reels/<AAAA-MM-DD> Tanda <N>/` (nombres `NN-slug.mp4`, sin sufijos), `portadas/NN-slug.jpg` y la guía de publicación.
   - Drive, **solo cuando Matías autoriza esos videos**: copiar los `.mp4` finales aprobados **y siempre sus portadas** (`portadas/`) a `~/Library/CloudStorage/GoogleDrive-hello@aftercode.dev/Mi unidad/Interno/Marketing/Reels/<AAAA-MM-DD> Tanda <N>/` (Google Drive para escritorio los sube). Nada más: ni crudos, ni cuadros, ni planes, ni guiones. Crear la carpeta de la tanda también requiere su OK.
   Contar qué se hizo en cada parte, qué palabras se corrigieron y qué conviene revisar. Actualizar el estado en `Marketing/contenido/REGISTRO.md` (`editado`).
10. **Cambios:** aplicar lo que pida Matías sobre la misma carpeta (vN+1) y, si es una preferencia de estilo, agregarla a "Decisiones de Matías" en `references/estilo-edicion.md`.

## Recursos

- `references/estilo-edicion.md`: estilo aprobado, aprendizajes de las referencias y checklist.
- `references/plan.md`: formato de `plan.json` y cómo sincronizar.
- `assets/estilo.css`: paleta (#16161D, blanco, magenta #F30C70), Poppins, animaciones base (`in`, `pop`, `slideUp`, `rowIn`, `slam`, `shake`, `grow`, `pulse`, `hdr`, `fadeIn`, `fadeOut`) y componentes (`.hdr`, `.chip`, `.card`, `.row2`, `.stamp`, `.qnode`).
- `scripts/portada.py`: portada 1080x1920 con el título del video sobre un cuadro de su animación.
- `scripts/musica_pro.py`: **música por defecto** (7/12). Bases con calidad de producción, estilo EDM "fashion tech" suave: `fashion_tech`, `fashion_noche`, `fashion_luz` (`--lista`, `--semilla N` para variantes). Necesita numpy y scipy: correr con `~/.cache/aftercode-reels/venv/bin/python` (crearlo con `python3 -m venv ~/.cache/aftercode-reels/venv && ~/.cache/aftercode-reels/venv/bin/pip install numpy scipy`). Sale en `~/Movies/Aftercode/musica/`.
- `scripts/medir_mezcla.py <trabajo>`: mide la voz contra la música tal como las mezcla `montar.py`. Correrlo **antes de entregar** cada video con música: la voz tiene que quedar ~20 dB arriba (dice OK desde 18 dB). Si la toma salió más baja, bajar `volumen_db` (ej. -24).
- `scripts/musica.py`: bases simples sin dependencias (mono, suenan básicas); solo si no hay venv.
- `scripts/`: `preparar.py`, `mirada.py` (+ `mirada.swift`, se compila solo en `~/.cache/aftercode-reels/`), `render_anim.py`, `montar.py` (usan `herramientas.py` y `subtitulos.py`).
