# Archivos de salida

Todo lo que produce el agente vive en `Marketing/contenido/`, nunca dentro de la skill.

```
Marketing/contenido/
├── REGISTRO.md                     # una fila por video, siempre actualizado
├── banco-de-ideas.md               # ideas para elegir; marcar las usadas
├── planes/
│   └── YYYY-MM-DD-N-dias.md        # sprint de N días: bocetos de cada video
├── semanas/
│   └── YYYY-MM-DD-semana/          # fecha del lunes
│       ├── PLAN.md                 # los 7 videos: día, pilar, serie, hook, estado
│       └── guiones/
│           └── YYYY-MM-DD-slug.md  # un guion por video (formato en guiones.md)
└── revisiones/
    └── YYYY-MM-revision.md         # revisión mensual con números y decisiones
```

## Videos

Los archivos de video (crudos y editados) **no van al repo**. Quedan en una carpeta de trabajo de Matías (por ejemplo `~/Movies/Aftercode/YYYY-MM-DD-slug/`) o en Drive. En el guion se anota la ruta.

El script de edición escribe sus intermedios y el resultado al lado del video original, nunca en el repo.

## REGISTRO.md

Mantener la tabla con estas columnas, en este orden. Una fila por video, la más nueva arriba.

`| Fecha | Slug | Pilar | Serie | Rubro | Hook (tipo) | Dur. s | Estado | TT vistas | TT % completo | TT retención | TT comp+guard/1k | Trial vistas | Trial salteo | Trial envíos/1k | DMs | Llamadas | Aprendizaje |`

Las métricas se cargan a las 72 h. Si falta un dato, dejar `—`, no inventarlo.

## No sobrescribir

Antes de crear una semana o un guion, revisar si ya existe. Si existe, actualizarlo o preguntar.
