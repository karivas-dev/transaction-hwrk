"""Validación independiente de registros de transacciones."""

from dataclasses import dataclass
from typing import Any


@dataclass
class InvalidRecord:
    position: int
    original: Any
    errors: list[str]


def validate_record(record: Any, position: int) -> list[str]:
    if not isinstance(record, dict):
        return ["El registro no es un objeto JSON."]

    errors: list[str] = []
    if not record:
        errors.append("El objeto está vacío.")
    if any(not isinstance(key, str) or not key.strip() for key in record):
        errors.append("Contiene nombres de campo vacíos o inválidos.")
    return errors
