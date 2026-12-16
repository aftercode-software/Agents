# Grabación y edición

## Equipo de Matías

iPhone 17 Pro + DJI Mic Mini (1 transmisor). Alcanza: no comprar nada más salvo un trípode o soporte si no hay.

- **iPhone:** cámara trasera en 1x, vertical, 4K a 30 fps (permite zooms en edición sin perder calidad). Si el editor trabaja en una compu lenta: Ajustes → Cámara → Formatos → "Más compatible". Mantener apretado sobre la cara para bloquear foco y exposición (AE/AF). La frontal sirve si graba solo y no puede encuadrar con la trasera.
- **DJI Mic Mini:** receptor enchufado al USB-C del iPhone; la app Cámara lo toma sola. Transmisor en la remera, a un palmo de la boca, sin que roce la ropa. Cancelación de ruido activada si hay ruido de calle o aire acondicionado. Peluche (antiviento) afuera.
- **Antes de cada tanda:** grabar 10 s de prueba y escucharlos con auriculares. Batería del micrófono y del iPhone cargadas y modo avión o No molestar para que no entren llamadas.

## Checklist de grabación

- Celular con la cámara de atrás si hay alguien que encuadre; si no, la frontal está bien. 1080x1920 (vertical), 30 fps.
- Luz de frente (ventana o una luz), nunca a contraluz.
- Micrófono de solapa inalámbrico. El audio importa más que la imagen.
- Fondo prolijo y sin pantallas con Brain, datos de clientes, chats ni contraseñas.
- Ojos a la lente, no a la pantalla.
- Guion en viñetas al lado de la cámara o en teleprompter. No leer palabra por palabra.
- Grabar por partes: una toma por bloque del guion. Si te trabás: 2 s de silencio y repetí **el bloque entero** desde el principio. La edición se queda con la **última** toma de cada bloque (así se puede automatizar).
- Mismo set y misma luz para todo el lote.
- Teleprompter con una frase por pantalla: menos errores y menos muletillas, que en español son lo más difícil de limpiar.
- Arrancar directo con el hook. Dos segundos de silencio antes y después de cada toma para cortar fácil.
- Grabar el hook 2 o 3 veces con distinta energía.
- Capturas de pantalla o grabaciones de pantalla del B-roll preparadas antes (sin datos reales).
- Lote: 5 a 7 videos en una tarde, cambiando de remera o de lugar cada 2 o 3 para que no parezca todo el mismo día.

## Edición

- **Cortes:** sacar silencios, muletillas y tomas falladas (jump cuts). Ritmo: algo cambia cada 2-3 s.
- **Zoom:** acercar 10-20% cada vez que cambia la idea o en la frase importante.
- **Subtítulos:** siempre. 2 a 4 palabras por bloque, grandes, alto contraste, resaltando la palabra clave. Corregir "Aftercode", nombres propios y términos técnicos.
- **Texto del hook:** en el primer frame, 5 a 8 palabras, arriba de la cara.
- **B-roll:** capturas o grabaciones de pantalla cuando se habla de software. Sin datos reales.
- **Música:** muy baja debajo de la voz, o nada. En Instagram, preferir audio de la biblioteca de Instagram si se agrega en Edits.
- **Volumen:** normalizar la voz a -14 LUFS.
- **Duración:** 30-45 s; recortar todo lo que no sume.
- **Final:** el remate o el dato fuerte cerca del final; el CTA corto.

## Zonas seguras (1080x1920)

No hay especificación oficial y cambia con las versiones de la app. Margen prudente:

- arriba: ~130 px libres;
- abajo: 250 a 480 px libres (la descripción y botones);
- derecha: ~150 px libres (botones de TikTok, más anchos que en Instagram).

Subtítulos en el tercio medio, un poco por debajo de la cara. Chequear siempre con un borrador en TikTok.

## Exportación

- MP4 H.264, 1080x1920, 30 fps, audio AAC.
- Un único archivo maestro sin marca de agua que se sube a TikTok y después a Instagram.
- Nombre: `YYYY-MM-DD-slug.mp4`.
- Los videos no se guardan en el repo (ver `archivos-salida.md`).

## Edición local con el agente

La skill `edicion-reels` edita en la Mac con herramientas gratis (ffmpeg-full, whisper.cpp, Chrome): corta pausas, alterna cámara y voz en off con animaciones sincronizadas, pone subtítulos en pastilla y normaliza el audio. Ver `../../edicion-reels/SKILL.md`.

## Tres formas de editar rápido

| Opción | Costo | Tiempo de Matías por video (estimado) | Cuándo |
| --- | --- | --- | --- |
| **B. Local** (skill `edicion-reels`) | Gratis | 5-10 min de revisión | Opción por defecto: estilo aprobado. |
| **A. Submagic API** | ~USD 41-69/mes | 5-8 min | Si B tarda más de 10 min por video o las retomas fallan. |
| **C. CapCut con proyecto molde** | Gratis | 12-20 min | Si no hay compu a mano o se quiere retocar a mano. |

Tiempos estimados, no medidos: anotar los reales en la primera semana.

**Submagic API** (`POST /v1/projects`): `language: "es"`, tema propio (`userThemeId`), `removeSilencePace: "fast"`, `removeBadTakes: true` (saca retomas), `magicZooms: true`, `hookTitle` y un `dictionary` con "Aftercode", "ARCA", "Legali". Cobra por minuto redondeado hacia arriba. Probar con 3 videos antes de pagar anual.

**CapCut con molde:** un proyecto con el estilo de subtítulos guardado como preset, la placa "DÍA N/30", la música baja y el cierre ya puestos. Para cada video se duplica y se cambia el clip.

## Receta rápida en CapCut / Edits

1. Importar las tomas en orden y borrar las falladas.
2. Cortar silencios (CapCut: "Eliminar pausas"; o a mano).
3. Subtítulos automáticos en español → corregir → estilo grande con resaltado.
4. Texto del hook en el primer frame.
5. Zooms en los cambios de idea; B-roll de pantalla.
6. Exportar 1080p 30 fps.
