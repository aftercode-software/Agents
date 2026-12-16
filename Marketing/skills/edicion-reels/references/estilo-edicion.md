# Estilo de edición

Guía de estilo para las partes en voz en off y los videos sin cámara. Sale de dos referencias que eligió Matías (noviembre 2026, cuenta alvaro.lazarus): "Véndele esto a un dentista por $3,000" (46 s, todo en off, diagrama de flujo) y "Hagamos nuestra propia IA" (2 min, mascota + capas 1/8 a 8/8). Se copian patrones, nunca diseños ni textos.

## Lo que funciona en las referencias

1. **Algo cambia cada 1 a 1,5 s, sincronizado con la palabra.** Cuando la voz nombra algo, ese algo aparece, se enciende o se mueve en ese momento. Nunca una imagen quieta con zoom lento.
2. **Un solo lienzo que evoluciona**, no diapositivas sueltas. Un diagrama que se va armando y una "cámara" que se desplaza de un nodo al siguiente, o un personaje central al que se le suman elementos.
3. **Encabezado fijo arriba** con la promesa del video (el gancho), en blanco y la palabra clave en color. Debajo, un chip de estado que avanza: "PASO 1 · Escucha", "PASO 2 · Entiende"… o un contador "2/8".
4. **Progreso visible** (paso N, N/8, reloj que corre): da motivo para mirar hasta el final.
5. **Números y sellos que saltan** ("Todo en 41 segundos", "$500 → REAL $50") con un rebote corto.
6. **Subtítulos de 1 a 3 palabras en una pastilla blanca** con texto oscuro y la palabra clave en color, a 60-65% de la altura. Muy legibles sobre cualquier fondo.
7. **Fondo oscuro con grilla o textura sutil**, conexiones que se iluminan (líneas que "corren" de un nodo al otro).
8. **Cierre con CTA animado:** una caja de comentario donde se escribe la palabra clave ("Comentá AGENDA") y se aprieta publicar.

## Cómo lo aplicamos en Aftercode

- Paleta de aftercode.dev: fondo #16161D / negro, blanco, acento magenta #F30C70 (en lugar del rojo o naranja de las referencias). Tipografía Poppins.
- Encabezado fijo con el gancho en las partes OFF; nunca recuadros sobre la cabeza de Matías en las partes a cámara.
- El "lienzo" natural de Aftercode es el **proceso del cliente**: un diagrama que se arma paso a paso (quién lo hace → pasos → dónde se traba → solución) y separa software, orden y estandarizar.
- Para casos de clientes: el antes como flujo desordenado (chats, papeles) que se reordena en el después.
- Animaciones en HTML/CSS renderizadas cuadro por cuadro (ver `grabacion-y-edicion.md`), sincronizadas con los tiempos por palabra de la transcripción.
- Duración de cada animación de entrada: 0,25 a 0,5 s con rebote corto; nada entra más lento que eso.

## Decisiones de Matías (17/11/2026, video "Te cotizaron")

Aprobado como estilo fijo:

- **Subtítulos en pastilla blanca:** Poppins ExtraBold, texto #16161D, palabras clave en magenta #F30C70, 1 a 3 palabras por bloque, a unos 540 px del borde inferior.
- **Animaciones sincronizadas con la voz** en las partes OFF: encabezado fijo con el gancho, indicador PASO N/4, diagrama del proceso que se arma y la cámara que se desliza entre nodos.
- **Partes a cámara limpias:** solo subtítulos. Nada de recuadros ni títulos sobre la cabeza.
- **Animaciones seguidas** (30/11): si dos animaciones van una detrás de otra, la segunda no vuelve a hacer entrar el encabezado (queda fijo) y la primera termina en el mismo encuadre con el que arranca la segunda, para que el pase no salte.
- **Música variada** (2/12): no repetir siempre la misma base; cada tanda usa estilos distintos a la anterior y dentro de la tanda alternarlos.
- **Estilo de música aprobado como referencia** (7/12): tecnológico pero suave, que enganche y que no suene barato, como "Endless Sunrise" de Infraction (EDM fashion/tech). Usar `musica_pro.py` (familia `fashion_*`, variando estilo y `--semilla` entre videos). Las bases de `musica.py` sonaban básicas y no le gustaron. Con estas bases usar `volumen_db` **-19** (7/12: a -11 le pareció muy fuerte): la voz queda ~20 dB por encima de la música mientras habla; la música apenas acompaña. Medir siempre voz vs. música antes de entregar.
- **Subtítulos sincronizados** (2/12): antes de entregar, revisar que los subtítulos acompañen el audio, sobre todo en los cierres y en tramos con retomas; si whisper amontona o corre palabras, `preparar.py --retranscribir`.
- **Siempre mirando a cámara** (30/11): si baja la vista mientras habla al principio o al final de una toma, se corta (aunque se pierda alguna palabra) o se usa otra toma donde mire a cámara, aunque no sea la última.
- **Las tomas a cámara nunca se tapan** (30/11): nada de placas, congelados ni animaciones sobre Matías mientras habla a cámara; las animaciones van solo en las partes OFF del guion. Para no mostrarlo leyendo: cortes ajustados a sus palabras, elegir bien la toma y cortar en los silencios.
- **Encuadre limpio** (30/11): que no asomen luces del techo, paneles ni cables en el borde del cuadro; si aparecen, recortarlos con `zoom` y `foco_y` en las tomas a cámara (sin desenfocar).
- **No desenfocar el fondo.** El monitor detrás de Matías muestra la web de Aftercode a propósito. Solo tapar algo si aparecen datos de clientes o Brain, y avisarle antes.
- Zoom de 1,1 a 1,15 en algunas tomas a cámara para dar ritmo; sin zoom lento sobre gráficos.
- **Audio:** limpieza `media` (filtro de graves + reducción de ruido + compuerta suave) elegida de oído el 24/11; sale a -14 LUFS.
- **Música de fondo** (24/11, en prueba): base suave que baja cuando habla Matías, `volumen_db` -2 (un poco más alta que la primera prueba). Se está probando un estilo distinto por video para elegir.
- **Retomas y mirada** (23/11): siempre va la última toma; se corta antes de que baje la vista para leer. Si habla mientras lee, no se tapa (ver regla del 30/11): se elige otra toma si hace falta.
- **Cuando el video explica un proceso, la animación es la protagonista** (decisión del 23/11, video "comunicación entre áreas"): se permiten tramos largos en voz en off (25-30 s) con Matías a cámara solo en el gancho y el cierre. En esos tramos, la animación tiene que cambiar cada 1-1,5 s y llevar encabezado fijo e indicador de avance.

## Versión B para la cuenta de Aftercode (11/12/2026)

Se edita desde **su propio crudo** (la toma B), en otra carpeta de trabajo (`<fecha>-<slug>-b`), con `salida` `NN-<slug>-b.mp4`. Tiene que diferenciarse de la A en todo lo que sea edición, no solo en el archivo:

- **Música:** otra base (otro estilo o `--semilla` de `musica_pro.py`).
- **Título:** otra `placa` y otro encabezado de animación (mismo tema, otras palabras).
- **Animaciones:** misma idea con otra composición (otro orden de elementos, otro layout o colores de acento), y re-sincronizadas con las palabras de la B.
- **Encuadre:** otros `zoom` y `foco_y` en los planos a cámara.
- **Subtítulos:** otro `palabras_por_bloque` (2 si la A usó 3) y otras palabras clave.
- **Portada:** otro título con sinónimos (sale de la `placa` de la B: "¿TE PARECIÓ CARO?" → "¿TE SALIÓ UN DINERAL?"; "¿DE QUIÉN ES EL CÓDIGO?" → "¿EL CÓDIGO ES TUYO?") y otro cuadro de fondo (`--cuadro`). Se guarda como `portadas/NN-<slug>-b.jpg`.

Nunca espejar, acelerar, recortar o filtrar el archivo A para hacer la B.

## Checklist de una parte OFF

- [ ] Algo aparece o cambia al menos cada 1,5 s, en sincronía con la voz.
- [ ] Encabezado fijo con el gancho.
- [ ] Indicador de progreso si hay pasos.
- [ ] Ningún zoom lento sobre imagen fija.
- [ ] Subtítulos legibles sobre el gráfico (pastilla o borde grueso).
- [ ] Colores y tipografía de Aftercode.
