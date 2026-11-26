"""Interfaz CLI interactiva."""

import json
from pathlib import Path
from typing import Callable

from .agents import Agent, load_agent_profiles
from .metrics import calculate_metrics
from .normalizer import load_json_records, load_rules, normalize_records
from .skills import build_skill_registry
from .skills.base import SkillContext
from .transaction import Transaction
from .validator import InvalidRecord


class TransactionApp:
    def __init__(
        self,
        rules_path: str | Path,
        agents_config_path: str | Path | None = None,
        sample_data_path: str | Path | None = None,
    ):
        self.rules = load_rules(rules_path)
        self.transactions: list[Transaction] = []
        self.invalid: list[InvalidRecord] = []
        self.total_records = 0
        self._has_loaded_file = False
        project_dir = Path(__file__).resolve().parents[1]
        config_path = (
            Path(agents_config_path)
            if agents_config_path is not None
            else project_dir / "config" / "agents.json"
        )
        self.sample_data_path = (
            Path(sample_data_path)
            if sample_data_path is not None
            else project_dir / "data" / "transactions_mixed.json"
        )
        skill_registry = build_skill_registry()
        profiles = load_agent_profiles(config_path)
        self.agents = {
            agent_id: Agent(profile, skill_registry)
            for agent_id, profile in profiles.items()
        }

    def load_file(self, path: str) -> str:
        records = load_json_records(path)
        self.transactions, self.invalid = normalize_records(records, self.rules)
        self.total_records = len(records)
        self._has_loaded_file = True
        return f"Archivo cargado: {self.total_records} registros, {len(self.transactions)} válidos y {len(self.invalid)} inválidos."

    @staticmethod
    def _print_transactions(transactions: list[Transaction]) -> None:
        if not transactions:
            print("No hay transacciones para mostrar.")
            return
        print(f"{'ID':<14} {'MONTO':>12} {'MONEDA':<8} {'FECHA':<25} {'ESTADO':<9} FUENTE")
        print("-" * 85)
        for item in transactions:
            print(f"{item.id:<14} {str(item.amount):>12} {item.currency:<8} "
                  f"{item.timestamp:<25} {item.status:<9} {item.source}")

    def _require_data(self) -> bool:
        if not self.total_records:
            print("Primero debe cargar un archivo JSON.")
            return False
        return True

    def run(self, input_fn: Callable[[str], str] = input) -> None:
        if not self._has_loaded_file:
            try:
                print("Cargando archivo de ejemplo...")
                print(self.load_file(str(self.sample_data_path)))
            except (OSError, ValueError) as error:
                print(f"No se pudo cargar archivo de ejemplo: {error}")
        actions = {
            "1": self._load,
            "2": lambda: self._print_transactions(self.transactions),
            "3": lambda: self._filter("estado"),
            "4": lambda: self._filter("moneda"),
            "5": self._search,
            "6": self._show_metrics,
            "7": self._show_invalid,
            "9": lambda: self._run_agent(input_fn),
        }
        while True:
            print("\n=== Explorador de transacciones ===")
            print("1. Cargar archivo JSON\n2. Mostrar transacciones normalizadas\n"
                  "3. Filtrar por estado\n4. Filtrar por moneda\n5. Buscar por identificador\n"
                  "6. Mostrar métricas\n7. Mostrar inválidas\n8. Salir\n"
                  "9. Ejecutar agente especializado")
            option = input_fn("Seleccione una opción: ").strip()
            if option == "8":
                print("Hasta luego.")
                return
            action = actions.get(option)
            if action is None:
                print("Opción inválida.")
                continue
            try:
                action()
            except (OSError, ValueError) as error:
                print(f"No se pudo completar la operación: {error}")

    def _load(self) -> None:
        path = input("Ruta del archivo JSON: ").strip()
        print(self.load_file(path))

    def _filter(self, kind: str) -> None:
        if not self._require_data():
            return
        value = input(f"Valor de {kind}: ").strip().upper()
        found = [item for item in self.transactions
                 if (item.status if kind == "estado" else item.currency) == value]
        self._print_transactions(found)

    def _search(self) -> None:
        if not self._require_data():
            return
        identifier = input("Identificador: ").strip()
        self._print_transactions([item for item in self.transactions if item.id == identifier])

    def _show_metrics(self) -> None:
        if not self._require_data():
            return
        metrics = calculate_metrics(self.total_records, self.transactions, self.invalid)
        for key, value in metrics.items():
            print(f"{key}: {value}")

    def _show_invalid(self) -> None:
        if not self._require_data():
            return
        if not self.invalid:
            print("No hay registros inválidos.")
            return
        for item in self.invalid:
            print(f"\nPosición {item.position}: {item.original}\nErrores: {'; '.join(item.errors)}")

    def _run_agent(self, input_fn: Callable[[str], str]) -> None:
        if not self._require_data():
            return

        print("Agentes disponibles:")
        for agent_id, agent in self.agents.items():
            print(f"{agent_id}: {agent.profile.name} — {agent.profile.role}")
        agent_id = input_fn("Seleccione un agente: ").strip()
        agent = self.agents.get(agent_id)
        if agent is None:
            print("Agente desconocido.")
            return

        print(f"\n{agent.profile.context}")
        print("Instrucciones:")
        for instruction in agent.profile.instructions:
            print(f"- {instruction}")
        print("Restricciones:")
        for restriction in agent.profile.restrictions:
            print(f"- {restriction}")
        print("Skills disponibles:")
        for skill in agent.available_skills:
            print(f"{skill.name}: {skill.description} {skill.instructions}")
        skill_name = input_fn("Nombre de la skill: ").strip()
        raw_arguments = input_fn("Parámetros JSON (use {} si no hay): ").strip() or "{}"
        try:
            arguments = json.loads(raw_arguments)
        except json.JSONDecodeError as error:
            raise ValueError(f"Los parámetros no son JSON válido: {error.msg}.") from error
        if not isinstance(arguments, dict):
            raise ValueError("Los parámetros deben ser un objeto JSON.")

        context = SkillContext(
            tuple(self.transactions),
            tuple(self.invalid),
            self.total_records,
        )
        result = agent.run(skill_name, context, arguments)
        print(result.summary)
        print(json.dumps(result.data, ensure_ascii=False, indent=2))
