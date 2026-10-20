# Trabajos, mes anterior y propuestas

## Reconstruir el mantenimiento

La fuente principal es el chat de WhatsApp del cliente filtrado por el período; seguir [whatsapp.md](whatsapp.md) para extraer pedidos y entregas. Completar con las notas y capturas del usuario, tickets, registros de mantenimiento, informes del cliente y repositorios explícitamente indicados. Leer el plan/servicio vigente cuando exista; no trasladar «Plan Crecimiento» del ejemplo a un cliente sin esa fuente. Si no se conoce, preguntar solo si hace falta para completar el campo o dejar la ausencia explícita.

Agrupar por trabajo o incidencia real: problema/necesidad, cambio realizado, fecha o período, estado y efecto para el cliente. Diferenciar corrección, actualización de contenido, mantenimiento preventivo y nueva funcionalidad. La actualización de plugins y las copias de seguridad semanales son tareas fijas del servicio: van siempre en el informe, pero no se cuentan como arreglos en la comparación con el mes anterior. Explicar mejoras técnicas en términos concretos sin inflar beneficios ni afirmar resultados que no se midieron.

Cuando se aporte un repositorio, comprobar su ruta e instrucciones y revisar el historial acotado al intervalo, seguido de los diffs pertinentes. El historial Git acredita cambios de código; no acredita por sí solo despliegue, disponibilidad, aceptación ni QA de producción. Un trabajo puede tener varios commits y un commit puede agrupar varios trabajos. No equiparar commits con número de arreglos ni calcular horas facturables desde marcas de tiempo.

## Comparación de arreglos pedida por el usuario

Comparar con el **mes calendario anterior al informado**, usando su informe y fuentes de trabajos. Además de la comparación de tráfico, incluir una comparación propia de mantenimiento; una no reemplaza la otra.

Usar, cuando haya evidencia suficiente, la misma unidad en ambos períodos: incidencias/trabajos únicos completados, agrupados con el mismo criterio. Mostrar las diferencias de tipo y alcance, asuntos recurrentes, pendientes resueltos y continuidad del trabajo. Las nuevas funcionalidades no deben aparecer como correcciones para aumentar el conteo.

Una tabla breve puede usar **Aspecto / Mes anterior / Mes informado / Cambio** y reutilizar la estética de la tabla comparativa del ejemplo. Si las fuentes permiten contar, presentar cantidades de arreglos únicos; si solo permiten una comparación cualitativa, decirlo. Deduplicar reintentos, subtareas y varias entradas de la misma incidencia. Para cero o datos faltantes, aplicar [metricas-y-capturas.md](metricas-y-capturas.md).

Un informe anterior sin registro de trabajos no demuestra cero arreglos. Sin el mes anterior, informar «No se dispone del registro de arreglos del mes anterior» y explicar los trabajos actuales. Un informe más antiguo puede aportar contexto histórico con su fecha real. No comparar diferentes duraciones o criterios como si fueran dos meses equivalentes. No presentar más arreglos como mayor calidad ni menos arreglos como falta de servicio: explicar la naturaleza del trabajo y la evidencia disponible.

## Propuestas de mejora

Proponer solo mejoras justificadas por las métricas, incidencias, contenido o necesidades observadas. Para cada una, expresar problema u oportunidad, acción recomendada, beneficio esperado y prioridad razonada. Separar una recomendación de un trabajo realizado, aprobado o incluido en el plan. Mencionar dependencias materiales, pero no inventar precios, horas, fechas de ejecución o alcance contractual.

Para clientes sin medición, configurar Analytics puede ser una propuesta útil. Si no hay oportunidades fundadas, indicar que no surgen propuestas adicionales de las fuentes del período, sin llenar el informe de recomendaciones genéricas.
