"""Auditoría de errores retenidos durante la normalización."""

from collections import Counter, defaultdict
from collections.abc import Mapping

from .base import SkillContext, SkillResult


class DataQualitySkill:
    name = "data_quality"
    description = "Agrupa errores de registros inválidos y señala sus posiciones."
    instructions = (
        "Resume cada motivo de rechazo, conserva las posiciones originales y "
        "ofrece recomendaciones basadas en los errores observados."
    )

    def execute(
        self,
        context: SkillContext,
        arguments: Mapping[str, object],
    ) -> SkillResult:
        if arguments:
            raise ValueError("La auditoría de calidad no acepta parámetros.")

        counts: Counter[str] = Counter()
        positions: dict[str, list[int]] = defaultdict(list)
        for record in context.invalid_records:
            for error in record.errors:
                counts[error] += 1
                positions[error].append(record.position)

        issues = [
            {
                "error": error,
                "count": counts[error],
                "positions": positions[error],
            }
            for error in sorted(counts)
        ]
        recommendations = self._recommendations(counts)
        invalid_count = len(context.invalid_records)
        return SkillResult(
            self.name,
            (
                f"Registros inválidos: {invalid_count} de "
                f"{context.total_records}; motivos distintos: {len(counts)}."
            ),
            {
                "invalid_records": invalid_count,
                "total_records": context.total_records,
                "issues": issues,
                "recommendations": recommendations,
            },
        )

    @staticmethod
    def _recommendations(counts: Counter[str]) -> list[str]:
        recommendations: list[str] = []
        if any("Falta el campo" in error or "ausente" in error for error in counts):
            recommendations.append("Verifique que los campos obligatorios estén presentes.")
        if any("fecha" in error.lower() for error in counts):
            recommendations.append("Revise los formatos de fecha admitidos en rules.json.")
        if any("monto" in error.lower() for error in counts):
            recommendations.append("Revise los valores y formatos de monto de origen.")
        if any("moneda" in error.lower() for error in counts):
            recommendations.append("Compruebe las monedas y símbolos configurados en rules.json.")
        if counts and not recommendations:
            recommendations.append("Revise los errores y posiciones indicados antes de reintentar.")
        return recommendations
