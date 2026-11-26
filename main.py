"""Punto de entrada de la aplicación."""

from pathlib import Path

from src.interface import TransactionApp


if __name__ == "__main__":
    project_dir = Path(__file__).parent
    TransactionApp(
        project_dir / "rules.json",
        project_dir / "config" / "agents.json",
        project_dir / "data" / "transactions_mixed.json",
    ).run()
