# Nota técnica

## Decisiones de diseño

Se separaron carga, normalización, validación, métricas e interfaz en módulos
pequeños. `Transaction` es un `dataclass` inmutable y los montos usan `Decimal`
para evitar errores de precisión monetaria.

## Modelo y normalización

El modelo común contiene `id`, `amount`, `currency`, `timestamp`, `status` y
`source`. Las equivalencias y formatos se mantienen en `rules.json`. El origen
se identifica por sus campos distintivos. Un número como `10050` permanece
`10050`; no se infieren centavos ni tipos de cambio.

## Datos inválidos

Cada registro se procesa de forma independiente. Los válidos continúan y los
inválidos conservan posición, objeto original y lista de errores, sin detener el
archivo completo.

## Uso de inteligencia artificial como apoyo (editable)

> Complete esta sección con una descripción verídica de los ajustes, revisiones
> y decisiones que realmente haya realizado el estudiante.

## Mejoras futuras

Podrían añadirse más formatos de fecha, exportación de resultados y una capa de
presentación tabular más avanzada sin cambiar la lógica de negocio.
