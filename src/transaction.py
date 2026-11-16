"""Modelo de datos normalizado."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Transaction:
    id: str
    amount: Decimal
    currency: str
    timestamp: str
    status: str
    source: str

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "amount": str(self.amount),
            "currency": self.currency,
            "timestamp": self.timestamp,
            "status": self.status,
            "source": self.source,
        }
