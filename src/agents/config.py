"""Carga y validación de perfiles configurables de agentes."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class AgentProfile:
    name: str
    role: str
    context: str
    instructions: tuple[str, ...]
    skills: tuple[str, ...]
    restrictions: tuple[str, ...]


def load_agent_profiles(path: str | Path) -> dict[str, AgentProfile]:
    with Path(path).open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict) or not data:
        raise ValueError("La configuración de agentes debe ser un objeto JSON no vacío.")

    profiles: dict[str, AgentProfile] = {}
    for agent_id, settings in data.items():
        if not isinstance(agent_id, str) or not agent_id.strip():
            raise ValueError("Cada agente debe tener un identificador no vacío.")
        if not isinstance(settings, dict):
            raise ValueError(f"La configuración de {agent_id} debe ser un objeto.")
        profiles[agent_id] = AgentProfile(
            name=_required_text(settings, "name", agent_id),
            role=_required_text(settings, "role", agent_id),
            context=_required_text(settings, "context", agent_id),
            instructions=_text_list(settings, "instructions", agent_id),
            skills=_text_list(settings, "skills", agent_id, required=True),
            restrictions=_text_list(settings, "restrictions", agent_id),
        )
    return profiles


def _required_text(settings: dict[str, Any], key: str, agent_id: str) -> str:
    value = settings.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"El campo {key} de {agent_id} debe ser texto no vacío.")
    return value.strip()


def _text_list(
    settings: dict[str, Any],
    key: str,
    agent_id: str,
    required: bool = False,
) -> tuple[str, ...]:
    value = settings.get(key, [])
    if (
        not isinstance(value, list)
        or (required and not value)
        or any(not isinstance(item, str) or not item.strip() for item in value)
    ):
        raise ValueError(f"El campo {key} de {agent_id} debe ser una lista de textos válidos.")
    return tuple(item.strip() for item in value)
