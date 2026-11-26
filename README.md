# Normalización y exploración de transacciones

Aplicación educativa en Python 3 que carga transacciones JSON de distintos
proveedores, las convierte a un modelo común, conserva los registros inválidos
y permite explorarlas desde una CLI. Incluye skills deterministas y perfiles de
agente configurables; **no integra ni simula un LLM**.

## Requisitos y ejecución

- Python 3.10 o posterior.
- No requiere paquetes externos, claves API ni conexión de red.

Desde la carpeta del proyecto:

```bash
python3 main.py
```

Al iniciar, la aplicación carga `data/transactions_mixed.json` como ejemplo;
puede consultar de inmediato las transacciones, métricas o skills. La opción
`1` sigue permitiendo cargar otro archivo. La opción `9` ejecuta un agente
especializado y la opción `8` conserva su función original de salida.

Ejecute las pruebas con:

```bash
python3 -m unittest discover -s tests -v
```

## Arquitectura

```text
main.py                         Inicio de la CLI
rules.json                      Reglas de normalización
config/agents.json              Perfiles y skills permitidas por agente
.github/skills/                 Guías SKILL.md para asistentes de código
src/normalizer.py               Carga y normalización de registros
src/validator.py                Validación y conservación de errores
src/transaction.py              Modelo normalizado inmutable
src/metrics.py                  Métricas agregadas existentes
src/interface.py                Menú CLI e integración de agentes
src/skills/base.py              Contrato, contexto y resultado de una skill
src/skills/transaction_search.py Búsqueda determinista de transacciones
src/skills/data_quality.py      Auditoría de errores de normalización
src/agents/config.py            Carga y validación de perfiles
src/agents/agent.py             Ejecutor con acceso limitado a skills
tests/                          Pruebas de normalización, skills y agentes
```

La normalización y las métricas existentes siguen separadas de la presentación.
Una skill recibe un `SkillContext` y parámetros explícitos; sus
resultados comparten el tipo `SkillResult`. Los agentes son perfiles
configurados que limitan qué skills puede ejecutar cada uno. La selección de la
skill es explícita: no hay interpretación de lenguaje natural ni selección
automática.

Los archivos `.github/skills/<nombre>/SKILL.md` documentan el uso y las reglas
de cada capacidad para asistentes de código. Son guías de trabajo, no el
ejecutor Python: la lógica que produce resultados está en `src/skills/` y se
valida con pruebas.

## Skills incluidas

- `transaction_search`: filtra transacciones válidas por uno o varios criterios
  (`id`, `status`, `currency`). La combinación es AND; estado y moneda ignoran
  mayúsculas. La guía para asistentes es
  [.github/skills/transaction-search/SKILL.md](.github/skills/transaction-search/SKILL.md).
- `data_quality`: agrupa errores de normalización, lista las posiciones de
  origen y formula recomendaciones según los errores realmente encontrados.
  No modifica los registros. La guía está en
  [.github/skills/data-quality/SKILL.md](.github/skills/data-quality/SKILL.md).

Ejemplo directo, sin iniciar la CLI:

```python
from src.normalizer import load_rules, normalize_records, load_json_records
from src.skills import TransactionSearchSkill
from src.skills.base import SkillContext

rules = load_rules("rules.json")
records = load_json_records("data/transactions_mixed.json")
valid, invalid = normalize_records(records, rules)
context = SkillContext(tuple(valid), tuple(invalid), len(records))

result = TransactionSearchSkill().execute(context, {"status": "success"})
print(result.summary)
print(result.data["transactions"])
```

## Agentes y configuración

`config/agents.json` define para cada perfil su nombre, rol, contexto,
instrucciones, restricciones y lista de skills habilitadas. Por ejemplo,
`transaction_explorer` solo puede buscar transacciones y
`data_quality_analyst` solo puede auditar registros inválidos. El ejecutor
rechaza cualquier skill no asignada al perfil.

Desde la opción `9` de la CLI, seleccione un agente, una de sus skills y sus
parámetros como objeto JSON. Ejemplo para buscar transacciones:

```json
{"status": "SUCCESS", "currency": "USD"}
```

La skill de calidad no acepta parámetros y se invoca con `{}`. El agente de
calidad también funciona si todos los registros son válidos: reporta cero
inválidos y ninguna recomendación.

## Añadir una skill

1. Cree un módulo bajo `src/skills/` que implemente el protocolo `Skill`:
   `name`, `description`, `instructions` y `execute(context, arguments)`.
2. Devuelva un `SkillResult` y valide explícitamente los parámetros admitidos.
3. Registre una instancia en `build_skill_registry()` en
   `src/skills/__init__.py`.
4. Añada el nombre de la skill a la lista `skills` de uno o más perfiles en
   `config/agents.json`.
5. Escriba pruebas independientes de la CLI y de autorización por perfil.

## Añadir un agente

Añada una entrada a `config/agents.json` con `name`, `role`, `context`,
`instructions`, `skills` y `restrictions`. Cada skill referenciada debe estar
registrada. El cargador valida la configuración al iniciar y el ejecutor
rechaza skills que no estén en la lista permitida.

## Reglas de normalización

Se reconocen los campos `id`/`transaction_id`/`ref`, `amount`/`total`,
`currency`/`currency_code`, `timestamp`/`created_at`/`date` y
`status`/`state`/`result`. Los estados se convierten a `SUCCESS`, `FAILED` o
`PENDING`. Las monedas soportadas están en `rules.json`.

Los valores numéricos no se convierten automáticamente de centavos: `10050`
significa `10050`. Los símbolos `€`, `$` y `£`, así como la coma decimal, se
interpretan según las reglas. No se realizan conversiones entre monedas.
