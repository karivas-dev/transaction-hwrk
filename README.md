# Normalización y Exploración de Transacciones Multifuente

Aplicación educativa en Python 3 que carga listas JSON con estructuras distintas,
normaliza sus transacciones, separa registros inválidos, calcula métricas y permite
explorarlos desde una interfaz CLI.

## Requisitos y ejecución

- Python 3.10 o posterior (por las anotaciones de tipo usadas).
- No requiere paquetes externos.

Desde la carpeta del proyecto:

```bash
python main.py
```

En el menú, seleccione `1` y use, por ejemplo, `data/transactions_mixed.json`.
Para ejecutar las pruebas:

```bash
python -m unittest discover -s tests -v
```

## Estructura

```text
main.py                 Punto de entrada
rules.json              Reglas configurables
src/transaction.py      Modelo inmutable normalizado
src/normalizer.py       Carga y transformación de registros
src/validator.py        Errores y validación de estructura
src/metrics.py          Métricas agregadas
src/interface.py        Menú CLI
data/                   Casos válidos y erróneos
tests/                  Pruebas independientes de la CLI
```

## Reglas y funcionalidades

Se reconocen los campos `id`/`transaction_id`/`ref`, `amount`/`total`,
`currency`/`currency_code`, `timestamp`/`created_at`/`date` y
`status`/`state`/`result`. Los estados se convierten a `SUCCESS`, `FAILED` o
`PENDING`. Las monedas soportadas están en `rules.json`.

Los valores numéricos no se convierten automáticamente de centavos: `10050`
significa `10050`. Los símbolos `€`, `$` y `£`, así como la coma decimal, se
interpretan según las reglas. No se realizan conversiones entre monedas.

El menú permite cargar otro archivo, listar, filtrar por estado o moneda, buscar
por ID, consultar métricas y revisar cada registro inválido con su posición,
contenido original y errores.
