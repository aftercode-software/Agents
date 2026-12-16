# Herramientas

Precios aproximados de noviembre 2026, de fuentes secundarias. Verificar antes de comprar.

## Edición

| Herramienta | Precio aprox. | Para qué |
| --- | --- | --- |
| CapCut | Gratis; Pro ~USD 20/mes | Edición completa, subtítulos y pausas automáticas. Sus términos (jun 2025) dan a CapCut una licencia amplia sobre lo que subís: no editar ahí material de clientes. |
| Edits (Meta) | Gratis | Exporta sin marca de agua, hasta 4K. Ideal para el paso a Instagram. |
| Descript | ~USD 16-24/mes | Editar el video editando el texto; borra muletillas. |
| Submagic | ~USD 19-39/mes | Subtítulos animados con resaltado. |
| Captions (Mirage) | ~USD 25/mes | Subtítulos y edición con IA en el celu. |
| VEED | ~USD 12-49/mes | Editor web. |
| OpusClip | ~USD 9-19/mes | Para recortar videos largos; poco útil en este flujo. |

Decisión: **nada con suscripción mensual**. Edits (gratis, sin marca de agua) o CapCut en sus funciones gratis, más el script local. Si se usa CapCut: algunas funciones (por ejemplo ciertos estilos de subtítulos o efectos) pueden ser Pro según versión; usar solo lo gratis. Compras únicas (micrófono, teleprompter de pago único) sí se pueden evaluar.

## Grabación

- **Micrófono:** DJI Mic Mini (kit 2 TX + 1 RX ~ARS 150.000-180.000 en Mercado Libre; verificar), Rode Wireless Micro (~USD 150, solo celular) o Hollyland Lark M2.
- **Teleprompter:** PromptSmart Pro (~USD 30, pago único) o BIGVU (gratis con marca de agua; pago ~USD 12-25/mes).
- **Luz:** ventana de frente o un aro/panel LED simple.

## Edición local (open source, para el agente)

| Herramienta | Uso |
| --- | --- |
| ffmpeg | Reencuadre, subtítulos quemados, volumen, exportación. |
| auto-editor | Corte de silencios. Ajuste típico: `--edit audio:threshold=0.02 --margin 0.3s,0.5s`. |
| whisper.cpp | Transcripción rápida en Mac, con tiempos para subtítulos. |
| faster-whisper / whisperX | Alternativas en Python con tiempos por palabra. |
| LosslessCut | Cortes sin recomprimir (interfaz gráfica). |

## Publicación y ventas

- Scheduler con MCP para el agente: ver `publicacion-automatizada.md` (recomendado: Metricool Starter).
- TikTok Studio e Insights de Instagram: métricas.
- Submagic API: edición automática con retomas, silencios, zooms y subtítulos (~USD 41-69/mes).
- ManyChat (u otra herramienta oficial de Meta): palabra clave en comentarios → DM automático.
- Cal.com o Calendly: agenda en el link de la bio.

## Skills externas evaluadas

No instaladas. Sirven de referencia o se pueden instalar con aprobación de Matías.

| Skill | Veredicto |
| --- | --- |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT) | Referencia principal. `social`, `content-strategy` y `video` se pueden instalar; están en inglés y orientadas a SaaS. De acá sale la idea del archivo de contexto compartido. |
| [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) (MIT) | La mejor candidata para edición: cortes, silencios, 9:16, subtítulos y loudness, todo local. Revisar el instalador antes. |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | Útil si se maquetan videos con código. Remotion requiere licencia paga para empresas de más de 3 personas. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (Apache-2.0) | Alternativa a Remotion con licencia libre. |
| [tenfoldmarc/video-edit-skill](https://github.com/tenfoldmarc/video-edit-skill) | Muy buen pipeline de talking-head, pero sin licencia: solo inspiración. |
| [vyralcontent/content-skills](https://github.com/vyralcontent/content-skills) (MIT) | Hooks, guiones y captions por plataforma. Leer, no instalar. |
| [sergebulaev/tiktok-skills](https://github.com/sergebulaev/tiktok-skills) (MIT) | 8 skills para TikTok (hooks, captions, plan, perfil, análisis de audiencia con Apify). Lo más útil: el auditor de perfil y el análisis de audiencia. Inspiración; Apify tiene costo. |
| [rediumvex/viral-hooks-skill](https://github.com/rediumvex/viral-hooks-skill) | 100 fórmulas de hook. Banco para traducir al voseo. |
| [gitroomhq/postiz-agent](https://github.com/gitroomhq/postiz-agent) | Skill oficial de Postiz para publicar. Solo si se elige Postiz. |
| [louisedesadeleer/cut-video](https://github.com/louisedesadeleer/cut-video) (MIT) | Corta silencios, muletillas y retomas, pero pensado para inglés. |

No se encontró ninguna skill sólida de marca personal o founder-led: esa parte es propia de este agente.
