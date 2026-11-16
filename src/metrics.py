"""Métricas calculadas sobre transacciones ya procesadas."""

from collections import Counter, defaultdict
from decimal import Decimal
from typing import Iterable

from .transaction import Transaction
from .validator import InvalidRecord


def calculate_metrics(total: int, valid: Iterable[Transaction],
                      invalid: Iterable[InvalidRecord]) -> dict:
    valid_list = list(valid)
    invalid_list = list(invalid)
    by_currency: dict[str, Decimal] = defaultdict(Decimal)
    for transaction in valid_list:
        by_currency[transaction.currency] += transaction.amount
    processed = len(valid_list) + len(invalid_list)
    return {
        "total_records": total,
        "processed": processed,
        "valid": len(valid_list),
        "invalid": len(invalid_list),
        "valid_percentage": (len(valid_list) / total * 100) if total else 0.0,
        "invalid_percentage": (len(invalid_list) / total * 100) if total else 0.0,
        "by_status": dict(Counter(item.status for item in valid_list)),
        "amount_by_currency": dict(by_currency),
    }
