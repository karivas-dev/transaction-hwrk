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

## Skills y perfiles deterministas

Las skills de búsqueda y auditoría implementan un contrato compartido y operan
sobre el contexto de la sesión sin depender de un agente. Los perfiles de
`config/agents.json` exponen distintas skills y el ejecutor limita el acceso a
las capacidades configuradas. La selección es explícita desde la CLI; el
proyecto no contiene llamadas a LLM ni simula generación de respuestas.

## Uso de inteligencia artificial como apoyo

Se utilizó un asistente de IA para analizar la arquitectura, proponer e
implementar skills, perfiles configurables, documentación y pruebas. El usuario
decidió mantener la solución determinista sin añadir un proveedor LLM y pidió
precargar el archivo de ejemplo. Las propuestas se contrastaron con la suite de
pruebas y una ejecución de la CLI; el asistente no sustituye la revisión final
del código por parte del estudiante.

## Mejoras futuras

Podrían añadirse más formatos de fecha, exportación de resultados y una capa de
presentación tabular más avanzada sin cambiar la lógica de negocio.
