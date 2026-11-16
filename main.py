"""Punto de entrada de la aplicación."""

from pathlib import Path

from src.interface import TransactionApp


if __name__ == "__main__":
    TransactionApp(Path(__file__).with_name("rules.json")).run()
