"""Ejecutor determinista que limita las skills según un perfil."""

from collections.abc import Mapping

from ..skills.base import Skill, SkillContext, SkillResult
from .config import AgentProfile


class Agent:
    def __init__(self, profile: AgentProfile, skills: Mapping[str, Skill]):
        missing = set(profile.skills) - skills.keys()
        if missing:
            raise ValueError(
                f"Skills no registradas para {profile.name}: {', '.join(sorted(missing))}."
            )
        self.profile = profile
        self._skills = skills

    @property
    def available_skills(self) -> tuple[Skill, ...]:
        return tuple(self._skills[name] for name in self.profile.skills)

    def run(
        self,
        skill_name: str,
        context: SkillContext,
        arguments: Mapping[str, object] | None = None,
    ) -> SkillResult:
        if skill_name not in self.profile.skills:
            raise PermissionError(
                f"El agente {self.profile.name} no tiene habilitada la skill {skill_name}."
            )
        return self._skills[skill_name].execute(context, arguments or {})
