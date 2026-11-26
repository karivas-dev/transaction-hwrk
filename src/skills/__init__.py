"""Skills deterministas disponibles para los agentes configurados."""

from .base import Skill
from .data_quality import DataQualitySkill
from .transaction_search import TransactionSearchSkill


def build_skill_registry() -> dict[str, Skill]:
    skills: tuple[Skill, ...] = (TransactionSearchSkill(), DataQualitySkill())
    return {skill.name: skill for skill in skills}


__all__ = [
    "DataQualitySkill",
    "Skill",
    "TransactionSearchSkill",
    "build_skill_registry",
]
