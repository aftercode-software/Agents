# Publicación automatizada

Relevado en noviembre 2026. Las APIs y los planes cambian: verificar antes de pagar o configurar.

## Qué se puede automatizar y qué no

| Paso | ¿Automático? | Cómo |
| --- | --- | --- |
| Guion, caption, hashtags | Sí | Este agente |
| Grabar | No | Matías |
| Editar | Casi | skill `edicion-reels` o Submagic API; revisión humana de subtítulos |
| Programar el TikTok diario | Sí | Scheduler con app de TikTok auditada (Metricool, Buffer, Postiz cloud, Blotato) |
| Audio en tendencia en TikTok | No | Modo borrador/notificación y elegir el sonido en la app |
| Leer métricas de TikTok | Sí | MCP de Metricool (incluye tiempo promedio y % completo) |
| Programar Trial Reel | Sí | Scheduler con soporte de trial (`graduation_strategy` `MANUAL` o `SS_PERFORMANCE`) |
| Leer métricas del trial | Sí | MCP o API de Instagram: `reels_skip_rate`, `ig_reels_avg_watch_time`, `shares`, `saved`, `views` |
| Pasar el trial al feed | **No** | Botón "Compartir con seguidores" en la app (la API no lo permite) |
| Responder comentarios y DMs | No | Matías, en la primera hora si se puede |

## Por qué no publicar directo con la API de TikTok

La Content Posting API de TikTok solo publica en privado (`SELF_ONLY`) hasta que la app pasa una auditoría, y TikTok no audita herramientas internas para subir a cuentas propias. Por eso se usa un scheduler que ya tenga su app aprobada. Lo mismo aplica a los MCP de comunidad para TikTok: publican en privado.

## Decisión de Aftercode: sin herramientas pagas mensuales

Matías decidió (noviembre 2026) **no pagar suscripciones**. El stack es:

| Paso | Herramienta gratis |
| --- | --- |
| Editar | Equipo de Aftercode o Matías: Edits (Meta) en el celu o CapCut con proyecto molde. Opcional: la skill `edicion-reels` deja el video editado con el estilo aprobado. |
| Publicar TikTok | A mano desde la app (2-3 min). Permite elegir audio en tendencia. |
| Trial Reel | A mano desde Instagram o Edits, activando "Prueba" y dejando la publicación automática apagada. |
| Métricas | Captura de TikTok Studio / Insights → el agente. Opcional: Metricool **plan gratis** (su MCP está incluido) solo para leer métricas, o el agente lee TikTok Studio en Chrome si Matías lo autoriza. |

No proponer herramientas pagas salvo que Matías lo pida. Si alguna vez se reconsidera, las opciones relevadas fueron Metricool Starter (~USD 20/mes, con MCP), Postiz cloud (USD 29), Blotato (~USD 29) y Submagic (~USD 41-69, edición). No usar Postiz self-hosted para TikTok: sin app auditada publica en privado. No usar MCP de comunidad para Instagram o TikTok (tokens en local, sin mantenimiento).

## Requisitos de las cuentas

- Instagram: cuenta **profesional** (creador) y pública. Trial Reels requiere elegibilidad para recomendaciones; las fuentes citan entre 200 y 1.000 seguidores. Revisar en Configuración → Estado de la cuenta.
- TikTok: cuenta personal o de empresa conectada al scheduler. Una cuenta de empresa pierde música comercial de tendencia; para un founder hablando a cámara no importa.

## Flujo diario si algún día se conecta un scheduler

1. El agente sube el video editado del día al scheduler (vía MCP) con caption, palabra clave y horario. Si Matías quiere un sonido de tendencia, se manda como borrador y lo termina en la app (2 min).
2. A las 72 h el agente lee las métricas por MCP, las carga en `contenido/REGISTRO.md` y aplica la regla de `flujo-publicacion.md`.
3. Si pasa, el agente programa el **archivo original** como Trial Reel con `graduation_strategy: MANUAL`.
4. A las 72 h del trial, el agente lee las métricas y le dice a Matías si lo pasa al feed. Matías aprieta "Compartir con seguidores".
5. Una vez por semana, el agente compara pilares, formatos y hooks.

Ninguna fuente oficial dice que publicar por API o scheduler baje el alcance. Tampoco hay prueba de lo contrario. Si el alcance de los programados se ve sistemáticamente peor, probar una semana publicando a mano y comparar.

## Configuración pendiente (requiere a Matías)

- [ ] Crear o pasar a profesional (creador) la cuenta de Instagram de Matías.
- [ ] Opcional: cuenta gratis de Metricool y su MCP conectado a Claude Code, solo para métricas.
- [ ] Link de agenda para la charla de relevamiento en la bio.

El flujo base es manual: Matías (o el equipo) sube y pasa las métricas con capturas.
