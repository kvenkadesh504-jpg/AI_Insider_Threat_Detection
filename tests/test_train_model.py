import unittest
import numpy as np
from ai.train_model import train_neural_network


class TestTrainModel(unittest.TestCase):
    def test_train_neural_network(self):
        # Create minimal synthetic data
        np.random.seed(42)
        X_train = np.random.rand(20, 10)
        y_train = np.random.randint(0, 2, size=20)
        X_test = np.random.rand(5, 10)
        y_test = np.random.randint(0, 2, size=5)

        clf = train_neural_network(X_train, y_train, X_test, y_test)
        self.assertIsNotNone(clf)
        preds = clf.predict_proba(X_test)
        self.assertEqual(preds.shape[0], 5)
        self.assertEqual(preds.shape[1], 2)


if __name__ == "__main__":
    unittest.main()

