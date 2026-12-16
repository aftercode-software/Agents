# plan.json

Lo escribe el agente en la carpeta de trabajo, a partir de `bloques.json` y del guion (marcas CÁMARA / OFF). Las rutas son relativas a esa carpeta.

```json
{
  "fuente": "crudo.mov",
  "placa": "¿TE COTIZARON<br><span>SIN CONOCERTE?</span>",
  "salida": "te-cotizaron-v1.mp4",
  "piezas": [
    {"id": "gancho",   "inicio": 2.62,  "fin": 5.80,  "tipo": "cam",  "zoom": 1.0},
    {"id": "desconf",  "inicio": 6.30,  "fin": 7.85,  "tipo": "cam",  "zoom": 1.15},
    {"id": "off1",     "inicio": 11.08, "fin": 15.55, "tipo": "anim", "frames": "graficos/f_presupuesto"},
    {"id": "cotizar",  "inicio": 20.17, "fin": 24.15, "tipo": "cam",  "zoom": 1.0},
    {"id": "quien",    "inicio": 28.11, "fin": 30.15, "tipo": "anim", "frames": "graficos/f_proceso"},
    {"id": "pasos",    "inicio": 30.45, "fin": 31.55, "tipo": "anim", "frames": "graficos/f_proceso"},
    {"id": "cierre",   "inicio": 45.45, "fin": 50.75, "tipo": "cam",  "zoom": 1.08}
  ],
  "subtitulos": {
    "estilo": "pastilla",
    "palabras_por_bloque": 3,
    "correcciones": {"Desconfía": "Desconfiá", "necesitas.": "necesitás."},
    "claves": ["cotizaron", "procesos", "presupuesto", "nadie", "sistema", "necesitás"]
  }
}
```

## Campos

- `piezas`, en el orden en que se ven. Cada una toma `inicio`–`fin` del crudo (segundos, de `bloques.json`):
  - `cam`: Matías a cámara. `zoom` entre 1.0 y 1.18; alternar entre piezas seguidas para que el corte se note. `foco_y` (0 a 1, por defecto 0.35) mueve el encuadre del zoom hacia arriba o abajo.
  - `anim`: la voz de esa parte con la animación encima. `frames` es la carpeta que crea `render_anim.py`. Varias piezas seguidas con la misma `frames` forman **una sola animación continua**: `montar.py` calcula solo desde qué segundo toma cada una (`desde`).
- Retomas: si en `bloques.json` un bloque se repite, usar **el último** (regla de Matías, sin excepciones).
- `musica` (opcional): `{"archivo": "~/Movies/Aftercode/musica/lofi.wav", "volumen_db": -2}`. Base de fondo que baja sola cuando habla Matías (sidechain) y sale con fundido al final. Las bases se generan con `scripts/musica.py <estilo>` (`--lista` muestra los estilos); son sintetizadas, sin derechos de autor. También sirve una pista libre de derechos que pase Matías. Nunca usar temas comerciales.
- `limpieza_audio`: `media` (por defecto: filtro de graves, reducción de ruido y compuerta suave), `suave` o `no`. Subir o bajar si Matías escucha ruido de fondo o la voz suena procesada.
- `cubrir_con`: qué hacer si Matías habla mirando abajo en una toma a cámara. **Por defecto `cortar`** (regla de Matías: siempre mirando a cámara): se corta ese borde de la toma aunque se pierdan palabras, y `montar.py` avisa cuáles; si pasa en el medio de una toma, avisa para partirla o elegir otra toma (preferir otra toma, aunque no sea la última). `nada` deja la toma como está. `congelar` y `placa` no se usan salvo que él lo pida.
- Bordes de las tomas a cámara: `montar.py` las ajusta solo a 0,15 s antes de la primera palabra y 0,25 s después de la última (`bordes_manuales: true` en la pieza para desactivarlo).
- `placa`: el título del video (mismo texto que el encabezado de las animaciones, `<span>` = magenta). `montar.py` lo muestra a pantalla completa sobre los tramos en que Matías habla mirando abajo (`mirada.json`), para no mostrarlo leyendo. Los tramos en silencio se recortan solos.
- Pausas: no hace falta cortarlas aparte; quedan fuera porque las piezas usan solo los bloques hablados. Si dentro de un bloque hay una pausa larga, partirlo en dos piezas.
- `subtitulos.correcciones`: palabra de whisper → palabra correcta (voseo, "Aftercode", nombres propios, siglas como ARCA). Se respeta la puntuación tal como la escribió whisper.
- `subtitulos.reemplazos`: para frases que whisper entendió mal, una lista de `{"desde": s, "hasta": s, "texto": "..."}` en segundos del **crudo**: las palabras que empiezan en ese tramo se reemplazan por `texto`, repartido en el mismo tiempo. Usarlo también para corregir palabras comunes que no conviene cambiar en todo el video (por ejemplo "va" → "vas" en una sola frase).
- Whisper a veces inventa frases en silencios o ruido ("Gracias por ver el video", "CC por …", "Gracias."). Esos bloques no se usan.
- `subtitulos.claves`: palabras que van en magenta (las que cargan la idea; 1 por bloque como máximo).

## Tiempos para sincronizar la animación

`montar.py plan.json --tiempos` lista, para cada animación, cada palabra con su segundo **dentro de la animación** y la duración total a renderizar. Esos segundos son los `animation-delay` del HTML.
