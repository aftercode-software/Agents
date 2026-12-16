# Flujo de publicación

```
Guion → grabación → edición → TikTok (1 por día)
                                   │ 72 h
                                   ▼
                      ¿Ganador en TikTok? ── no → queda en TikTok, se anota el aprendizaje
                                   │ sí
                                   ▼
                      Trial Reel en Instagram (archivo original)
                                   │ 72 h
                                   ▼
                      ¿Ganador en el trial? ── no → queda como trial; opcional: nuevo hook y re-test una vez
                                   │ sí
                                   ▼
                      "Compartir con seguidores" (feed de Instagram)
```

Con un scheduler conectado, casi todo este flujo lo opera el agente: ver `publicacion-automatizada.md`.

## Semana tipo

- **Lunes:** el agente arma el lote de 7 guiones y revisa el registro de la semana anterior.
- **Una tarde:** Matías graba 5 a 7 videos seguidos.
- **Edición:** el mismo día o el siguiente (script local o CapCut/Edits).
- **Todos los días:** 1 TikTok. Durante las primeras 2-3 semanas rotar entre mañana (8-10 h), mediodía (12-14 h) y tarde-noche (18-21 h). Después usar el horario que muestre TikTok Studio en la pestaña de seguidores.
- **Cada día:** pasar al agente las métricas de los videos que cumplen 72 h.

## Paso 1: TikTok

- Subir el archivo editado (no grabar dentro de TikTok si se va a reusar).
- Texto de portada = texto del hook.
- Guardar como borrador primero y chequear que la interfaz no tape subtítulos ni texto.
- **Dos cuentas de TikTok, dos versiones** (decisión de Matías, 11/12/2026). Subir el mismo archivo a la cuenta personal y a la de Aftercode hizo que TikTok restringiera videos de las dos por "contenido no original". Desde ahora cada video tiene dos versiones:
  - **Versión A → cuenta personal de Matías.** Es la principal: se publica primero.
  - **Versión B → cuenta de Aftercode.** Otra toma grabada con el diálogo apenas cambiado (sinónimos, mismo mensaje), otra edición (ver `edicion-reels/references/estilo-edicion.md`), otro archivo, otro texto de publicación y otra portada.
  - **Distancia:** la B sale **al menos 7 días después** que la A. Nunca el mismo día ni seguidas.
  - En `REGISTRO.md`, cada versión tiene su fila (slug con sufijo `-b`) para medirlas por separado.
- No usar trucos para esquivar el detector (recortar 0,2 s, espejar, cambiar la velocidad): es evadir la moderación y empeora la cuenta.
- En Instagram sí se puede llegar a las dos cuentas con **una sola publicación**: desde la cuenta personal, invitando a Aftercode como colaborador.

## Paso 2: decidir a las 72 h

Datos a pasar (de TikTok Studio, captura o texto): vistas, tiempo promedio de visualización, % que lo vio completo, me gusta, comentarios, compartidos, guardados y seguidores ganados.

Calcular:

- `retención = tiempo promedio / duración`
- `compartidos+guardados cada 1.000 vistas`

**Regla de pase a Trial Reel:**

- Con menos de 10 videos registrados (no hay mediana propia): pasa si `% completo ≥ 40%` **o** `retención ≥ 50%`.
- Desde 10 videos: pasa si está en el **tercio superior** de los últimos 14 videos en retención **y** al menos en la mediana de compartidos+guardados cada 1.000 vistas.
- Excepción: un video con comentarios de dueños de pyme pidiendo más info o con DMs pasa siempre.

Estos umbrales no son oficiales de TikTok; son referencias de la industria (40-60% de visto completo se considera bueno) y se ajustan en la revisión mensual. Lo que manda es la comparación contra los propios videos.

## Paso 3: Trial Reel

- Subir el **archivo original exportado**, nunca la descarga de TikTok (Instagram no recomienda reels con marca de agua de otras apps y su política de originalidad de abril 2026 penaliza contenido no original).
- Si se editó en CapCut con textos o stickers propios de TikTok, re-exportar una versión limpia. Edits (app de Meta) sirve para retocar y exporta sin marca de agua.
- Activar "Trial" al publicar. Dejar la publicación automática **apagada** para decidir con datos propios.
- Caption y portada pueden cambiar respecto de TikTok; el hook en el video no.

Requisitos: cuenta pública y profesional (creador). Las fuentes difieren sobre el mínimo de seguidores (algunas hablan de 1.000). **Si la cuenta todavía no tiene la opción:** publicar los ganadores de TikTok directo como Reel normal y medir igual; activar el paso de trial cuando aparezca.

## Paso 4: decidir el trial a las 72 h

Instagram muestra los datos del trial a las ~24 h. Mirar a las 72 h: vistas, tasa de salteo (skip rate, % que pasó en los primeros 3 s), gráfico de retención, compartidos (envíos), me gusta y comentarios.

Los trials alcanzan menos que un reel normal: **comparar trial contra trial**, no contra reels del feed.

**Regla de pase al feed:**

- Con menos de 5 trials: pasa si la tasa de salteo es menor al 50% y tiene al menos un envío cada 100 vistas.
- Desde 5 trials: pasa si está en la mitad superior de los trials propios en envíos cada 1.000 vistas y no está en el tercio inferior en tasa de salteo.

Pasar al feed = usar "Compartir con seguidores" sobre el mismo trial. No volver a subirlo como reel nuevo (sería un duplicado dentro de Instagram).

## Registro

Cada video tiene una fila en `contenido/REGISTRO.md`. Estados: `guion` → `grabado` → `editado` → `tiktok` → `descartado` / `trial` → `feed` / `trial-flojo`.

Además del rendimiento, anotar siempre: rubro (si tiene), pilar, serie, tipo de hook y duración. Sin eso no se puede anichar después.

Ventas: anotar en la fila del video los DMs calificados y las llamadas que salieron de él. Es la métrica que más importa.
