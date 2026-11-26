"""Búsqueda reutilizable sobre transacciones normalizadas."""

from collections.abc import Mapping

from .base import SkillContext, SkillResult


class TransactionSearchSkill:
    name = "transaction_search"
    description = "Busca transacciones por identificador, estado o moneda."
    instructions = (
        "Combina todos los criterios proporcionados. Los estados y monedas "
        "se comparan sin distinguir mayúsculas."
    )
    _ALLOWED_ARGUMENTS = {"id", "status", "currency"}

    def execute(
        self,
        context: SkillContext,
        arguments: Mapping[str, object],
    ) -> SkillResult:
        unknown = set(arguments) - self._ALLOWED_ARGUMENTS
        if unknown:
            raise ValueError(f"Criterios no admitidos: {', '.join(sorted(unknown))}.")
        if not arguments:
            raise ValueError("Indique al menos un criterio: id, status o currency.")

        criteria: dict[str, str] = {}
        for key, value in arguments.items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"El criterio {key} debe ser texto no vacío.")
            normalized = value.strip()
            criteria[key] = normalized.upper() if key in {"status", "currency"} else normalized

        matches = [
            transaction
            for transaction in context.transactions
            if all(
                getattr(transaction, key) == value
                for key, value in criteria.items()
            )
        ]
        return SkillResult(
            self.name,
            f"Coincidencias encontradas: {len(matches)}.",
            {
                "criteria": criteria,
                "count": len(matches),
                "transactions": [item.to_dict() for item in matches],
            },
        )
