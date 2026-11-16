"""Interfaz CLI interactiva."""

from pathlib import Path
from typing import Callable

from .metrics import calculate_metrics
from .normalizer import load_json_records, load_rules, normalize_records
from .transaction import Transaction
from .validator import InvalidRecord


class TransactionApp:
    def __init__(self, rules_path: str | Path):
        self.rules = load_rules(rules_path)
        self.transactions: list[Transaction] = []
        self.invalid: list[InvalidRecord] = []
        self.total_records = 0

    def load_file(self, path: str) -> str:
        records = load_json_records(path)
        self.transactions, self.invalid = normalize_records(records, self.rules)
        self.total_records = len(records)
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
        actions = {
            "1": self._load,
            "2": lambda: self._print_transactions(self.transactions),
            "3": lambda: self._filter("estado"),
            "4": lambda: self._filter("moneda"),
            "5": self._search,
            "6": self._show_metrics,
            "7": self._show_invalid,
        }
        while True:
            print("\n=== Explorador de transacciones ===")
            print("1. Cargar archivo JSON\n2. Mostrar transacciones normalizadas\n"
                  "3. Filtrar por estado\n4. Filtrar por moneda\n5. Buscar por identificador\n"
                  "6. Mostrar métricas\n7. Mostrar inválidas\n8. Salir")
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
