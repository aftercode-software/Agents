---
name: informes-mantenimiento
description: Elaborar informes mensuales de mantenimiento web para clientes de Aftercode a partir del chat de WhatsApp exportado (filtrado por fechas), con trabajos realizados, tareas fijas del servicio, métricas de GA4/Search Console si existen, comparación con el mes anterior y propuestas de mejora, copiando la plantilla «Informe base mensual» y guardando un Google Doc en Cuentas del cliente.
---

# Informes Mantenimiento

Preparar un informe claro para el cliente sobre mantenimiento y uso de su sitio durante un período definido. Se copia siempre la plantilla «Informe base mensual» y se reemplaza su contenido con el del cliente; sus cifras, trabajos, fechas e interpretaciones pertenecen al ejemplo y no son datos del nuevo informe.

## Inicio

1. Si el usuario no indicó el cliente, preguntar **«¿Para qué cliente vamos a preparar el informe de mantenimiento?»**. No volver a pedir un cliente ya definido.
2. Separar el período informado de la fecha de creación. El usuario indica las fechas con las que se filtra el chat de WhatsApp; si no las indicó, proponer el último mes calendario completo con sus fechas exactas y resolverlo antes de leer el chat, extraer métricas o publicar. Preguntar solo por lo que falte para continuar: período, chat exportado u otras fuentes, capturas de métricas, o una ambigüedad real de cliente/acceso.
3. Leer [drive-y-plantilla.md](references/drive-y-plantilla.md): localizar al cliente bajo Cuentas, revisar informes anteriores y copiar la plantilla nativa. [clientes.md](references/clientes.md) contiene los identificadores verificados de Cuentas, de la plantilla y de Nutriterra; verificar vigencia y pertenencia al usarlos.

## Fuentes y elaboración

- **Chat de WhatsApp del cliente (fuente principal de trabajos).** Leer [whatsapp.md](references/whatsapp.md) y filtrar la exportación (`.zip` o `.txt`) por el período indicado con `scripts/filtrar_whatsapp.py`. De ahí salen los pedidos del cliente y lo que se le entregó; un pedido sin entrega no es un trabajo realizado.
- **Tareas fijas del servicio.** Todo informe incluye, dentro de «Cambios y mejoras realizadas este período» y con los mismos estilos, el bloque de mantenimiento preventivo: **actualización de los plugins necesarios** y **copias de seguridad semanales**. Se incluyen aunque el chat no las mencione, porque forman parte del servicio. Quitarlas o adaptarlas solo si el usuario indica que no aplican a ese cliente (por ejemplo, un sitio sin plugins); no inventarles cantidades, versiones ni fechas.
- Consultar las capturas y materiales aportados; reutilizar información confirmada en la conversación y documentos del cliente. No pedir una integración para poder trabajar con capturas.
- **Métricas, solo si el cliente las tiene.** Leer [metricas-y-capturas.md](references/metricas-y-capturas.md) para interpretar Google Analytics 4 (usuarios, visualizaciones, canales, páginas) y Google Search Console (clics, impresiones, CTR, posición media); comparar métricas solamente entre bases compatibles. Si no hay ninguna fuente de métricas, quitar las secciones de métricas de la copia en vez de dejarlas vacías. Consultar Analytics de forma directa si existen herramientas, sesión y permisos de lectura válidos. Un enlace por sí solo no acredita acceso ni configura la medición.
- Leer [mantenimiento-y-comparacion.md](references/mantenimiento-y-comparacion.md) para reconstruir trabajos, comparar arreglos con el mes calendario anterior y proponer mejoras. Además del chat, las fuentes pueden ser notas del usuario, tickets, informes previos o repositorios que el usuario identifique. No cambiar sitios ni repositorios de clientes.
- Usar `scripts/comparar_metricas.py` cuando ayude a calcular variaciones. Es una calculadora local, no una integración con Analytics ni un comprobador de comparabilidad.
- Redactar en español, con tono profesional y comprensible: qué se hizo, para qué sirve y qué muestran las fuentes. Mantener las secciones pertinentes del ejemplo y añadir, con sus mismos estilos, la comparación de arreglos y las propuestas solicitadas. No imponer un número de páginas ni añadir servicios, costos o promesas no acordados.

## Entrega

Cuando el usuario pida elaborar y guardar el informe, esa solicitud autoriza crear la carpeta de la fecha actual y el Google Doc en la cuenta del cliente. No añadir una confirmación rutinaria para guardarlo. La creación de esta skill no autoriza producir ahora un informe ficticio, programar ejecuciones mensuales ni enviarlo al cliente.

Usar las capacidades de Google Drive y Google Docs del agente en uso (Codex: plugin `Google Drive` y skills `google-drive:*`; Claude: conectores Google Drive, Docs y Sheets de claude.ai y la skill `google-workspace` si está disponible). La referencia exige copia nativa, edición preservando estilos y verificación del resultado. Si el entorno carece de acceso o de una capacidad necesaria, explicar el faltante concreto y avanzar con contenido independiente; no declarar guardado un archivo que no existe.

Verificar contenido, períodos, operaciones numéricas, capturas actuales, formato y carpeta destino. Revisar el PDF exportado cuando sea posible para comprobar la estética. Entregar el enlace al Google Doc y señalar brevemente cualquier dato o verificación pendiente. Guardar no equivale a enviar, compartir públicamente o publicar el informe fuera de la carpeta solicitada.
