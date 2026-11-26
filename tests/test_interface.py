import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.interface import TransactionApp


ROOT = Path(__file__).parents[1]


class TransactionAppTests(unittest.TestCase):
    def test_bundled_example_is_loaded_before_first_menu(self):
        app = TransactionApp(ROOT / "rules.json")
        options = iter(("2", "8"))
        output = io.StringIO()

        with redirect_stdout(output):
            app.run(input_fn=lambda _prompt: next(options))

        self.assertEqual(app.total_records, 3)
        self.assertEqual(len(app.transactions), 3)
        self.assertIn("Cargando archivo de ejemplo", output.getvalue())
        self.assertIn("tx_001", output.getvalue())


if __name__ == "__main__":
    unittest.main()
