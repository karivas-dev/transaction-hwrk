"""Conversión de estructuras de origen al modelo común."""

import json
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from .transaction import Transaction
from .validator import InvalidRecord, validate_record


FIELD_ALIASES = {
    "id": ("id", "transaction_id", "ref"),
    "amount": ("amount", "total"),
    "currency": ("currency", "currency_code"),
    "timestamp": ("timestamp", "created_at", "date"),
    "status": ("status", "state", "result"),
}


def load_rules(path: str | Path) -> dict:
    with Path(path).open(encoding="utf-8") as file:
        rules = json.load(file)
    if not isinstance(rules, dict):
        raise ValueError("La configuración debe ser un objeto JSON.")
    return rules


def load_json_records(path: str | Path) -> list[Any]:
    with Path(path).open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError("El archivo JSON debe contener una lista de registros.")
    return data


def identify_source(record: dict[str, Any], rules: dict) -> str:
    for source_rule in rules.get("source_rules", []):
        required = source_rule.get("required_fields", [])
        if all(field in record for field in required):
            return str(source_rule.get("name", "unknown"))
    if "transaction_id" in record or "total" in record:
        return "provider_total"
    if "ref" in record:
        return "reference_symbol"
    return "standard"


def _find_value(record: dict[str, Any], field: str) -> Any:
    present = [name for name in FIELD_ALIASES[field] if name in record]
    if not present:
        raise ValueError(f"Falta el campo {field}.")
    values = [record[name] for name in present]
    if len(set(map(repr, values))) > 1:
        raise ValueError(f"Campos ambiguos para {field}: {', '.join(present)}.")
    return values[0]


def normalize_amount(value: Any, rules: dict) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise ValueError("El monto está ausente o no es numérico.")
    text = str(value).strip()
    symbol_currency = None
    for symbol, currency in rules.get("currency_symbols", {}).items():
        if text.startswith(symbol):
            symbol_currency = currency
            text = text[len(symbol):].strip()
            break
    if not text:
        raise ValueError("El monto está vacío.")
    if "," in text and "." in text:
        text = text.replace(".", "").replace(",", ".")
    elif "," in text:
        text = text.replace(",", ".")
    text = re.sub(r"[^\d.+-]", "", text)
    try:
        amount = Decimal(text)
    except InvalidOperation as error:
        raise ValueError("El monto no es válido.") from error
    if not amount.is_finite() or amount < 0:
        raise ValueError("El monto debe ser un número finito no negativo.")
    return amount


def currency_from_record(record: dict[str, Any], rules: dict) -> str:
    value = record.get("currency", record.get("currency_code"))
    if value is not None:
        currency = str(value).strip().upper()
    else:
        amount_text = str(record.get("amount", ""))
        currency = next(
            (code for symbol, code in rules.get("currency_symbols", {}).items()
             if amount_text.strip().startswith(symbol)),
            "",
        )
    if currency not in rules.get("supported_currencies", []):
        raise ValueError(f"Moneda no soportada: {currency or 'ausente'}.")
    return currency


def normalize_timestamp(value: Any, rules: dict) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("La fecha está ausente o no es texto.")
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    formats = rules.get("date_formats", [])
    for date_format in formats:
        try:
            parsed = datetime.strptime(text, date_format)
            return parsed.isoformat()
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(text).isoformat()
    except ValueError as error:
        raise ValueError("La fecha tiene un formato desconocido.") from error


def normalize_status(value: Any, rules: dict) -> str:
    if not isinstance(value, str):
        raise ValueError("El estado está ausente o no es texto.")
    normalized = rules.get("status_mapping", {}).get(value.strip().lower())
    if normalized not in {"SUCCESS", "FAILED", "PENDING"}:
        raise ValueError(f"Estado no reconocido: {value}.")
    return normalized


def normalize_record(record: Any, position: int, rules: dict) -> Transaction:
    errors = validate_record(record, position)
    if errors:
        raise ValueError(" ".join(errors))
    assert isinstance(record, dict)
    values = {}
    for field in ("id", "amount", "timestamp", "status"):
        try:
            values[field] = _find_value(record, field)
        except ValueError as error:
            errors.append(str(error))
    if "currency" in record or "currency_code" in record:
        try:
            values["currency"] = _find_value(record, "currency")
        except ValueError as error:
            errors.append(str(error))
    elif not any(
        str(record.get("amount", "")).strip().startswith(symbol)
        for symbol in rules.get("currency_symbols", {})
    ):
        errors.append("Falta el campo currency.")
    if errors:
        raise ValueError(" ".join(errors))
    identifier = str(values["id"]).strip()
    if not identifier:
        errors.append("El identificador está vacío.")
    amount = normalize_amount(values["amount"], rules)
    if amount < 0:
        errors.append("El monto no puede ser negativo.")
    currency = currency_from_record(record, rules)
    timestamp = normalize_timestamp(values["timestamp"], rules)
    status = normalize_status(values["status"], rules)
    if errors:
        raise ValueError(" ".join(errors))
    return Transaction(identifier, amount, currency, timestamp, status,
                       identify_source(record, rules))


def normalize_records(records: list[Any], rules: dict) -> tuple[list[Transaction], list[InvalidRecord]]:
    valid: list[Transaction] = []
    invalid: list[InvalidRecord] = []
    for position, record in enumerate(records, start=1):
        try:
            valid.append(normalize_record(record, position, rules))
        except (ValueError, TypeError) as error:
            invalid.append(InvalidRecord(position, record, [str(error)]))
    return valid, invalid
