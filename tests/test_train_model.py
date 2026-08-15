import builtins
import importlib
import sys
import unittest
from unittest.mock import patch


class TestTrainModelImport(unittest.TestCase):
    def test_import_without_tensorflow_reports_clear_error(self):
        real_import = builtins.__import__

        def fake_import(name, globals=None, locals=None, fromlist=(), level=0):
            if name == "tensorflow":
                raise ImportError("No module named 'tensorflow'")
            return real_import(name, globals, locals, fromlist, level)

        sys.modules.pop("ai.train_model", None)
        with patch("builtins.__import__", side_effect=fake_import):
            module = importlib.import_module("ai.train_model")

        self.assertFalse(module.TF_AVAILABLE)
        self.assertIn("TensorFlow", module.MISSING_DEPENDENCY_MESSAGE)


if __name__ == "__main__":
    unittest.main()
