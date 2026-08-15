import unittest
import pandas as pd
from ai.feature_engineering import add_derived_features, build_feature_pipeline
from ai.risk_score import _heuristic_probability


class TestFeatureEngineering(unittest.TestCase):
    def test_off_hours_flag(self):
        df = pd.DataFrame([
            {"login_hour": 2, "failed_attempts_before": 0},
            {"login_hour": 14, "failed_attempts_before": 0},
        ])
        df = add_derived_features(df)
        self.assertEqual(df.loc[0, "off_hours_flag"], 1)
        self.assertEqual(df.loc[1, "off_hours_flag"], 0)

    def test_build_feature_pipeline_shapes(self):
        df = pd.DataFrame([{
            "browser": "Chrome", "os": "Windows", "device": "Desktop", "location": "Chennai",
            "login_hour": 10, "day_of_week": 2, "session_duration": 300,
            "request_frequency": 10, "failed_attempts_before": 0,
        }])
        X, encoders, scaler, cols = build_feature_pipeline(df, fit=True)
        self.assertEqual(X.shape[0], 1)
        self.assertEqual(X.shape[1], len(cols))


class TestHeuristicRisk(unittest.TestCase):
    def test_high_failed_attempts_increases_risk(self):
        low = _heuristic_probability({"failed_attempts_before": 0, "login_hour": 12,
                                       "request_frequency": 5, "location": "Chennai"})
        high = _heuristic_probability({"failed_attempts_before": 4, "login_hour": 2,
                                        "request_frequency": 90, "location": "Unknown_Foreign"})
        self.assertLess(low, high)


if __name__ == "__main__":
    unittest.main()
