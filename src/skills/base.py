"""Contratos compartidos por las capacidades reutilizables."""

from dataclasses import dataclass
from typing import Mapping, Protocol

from ..transaction import Transaction
from ..validator import InvalidRecord


@dataclass(frozen=True)
class SkillContext:
    transactions: tuple[Transaction, ...]
    invalid_records: tuple[InvalidRecord, ...]
    total_records: int


@dataclass(frozen=True)
class SkillResult:
    skill_name: str
    summary: str
    data: Mapping[str, object]


class Skill(Protocol):
    name: str
    description: str
    instructions: str

    def execute(
        self,
        context: SkillContext,
        arguments: Mapping[str, object],
    ) -> SkillResult: ...
