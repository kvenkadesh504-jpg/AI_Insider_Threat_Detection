"""
Trains the AI Neural Network threat detection model and saves model.pkl, scaler.pkl, encoders.pkl.
Run with: python -m ai.train_model
"""
import os
import pickle
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score, accuracy_score
from sklearn.neural_network import MLPClassifier

from ai.preprocess import load_dataset
from ai.feature_engineering import build_feature_pipeline

DATASET_PATH = "ai/dataset.csv"
MODEL_PKL_PATH = "ai/model.pkl"
SCALER_PATH = "ai/scaler.pkl"
ENCODERS_PATH = "ai/encoders.pkl"


def train_neural_network(X_train, y_train, X_test, y_test):
    """Trains an MLP Deep Neural Network classifier for threat detection."""
    print("Training Artificial Neural Network (MLPClassifier)...")
    clf = MLPClassifier(
        hidden_layer_sizes=(64, 32, 16),
        activation="relu",
        solver="adam",
        alpha=0.0001,
        batch_size=32,
        learning_rate_init=0.001,
        max_iter=100,
        random_state=42,
        early_stopping=True,
        n_iter_no_change=10,
        verbose=True,
    )
    clf.fit(X_train, y_train)

    y_pred_prob = clf.predict_proba(X_test)[:, 1]
    y_pred = (y_pred_prob >= 0.5).astype(int)

    acc = accuracy_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_pred_prob)

    print("\n=================== AI MODEL EVALUATION REPORT ===================")
    print(classification_report(y_test, y_pred, target_names=["Normal Login", "Insider Threat"]))
    print(f"Accuracy Score: {acc * 100:.2f}%")
    print(f"ROC-AUC Score:  {auc:.4f}")
    print("==================================================================\n")

    return clf


def main():
    if not os.path.exists(DATASET_PATH):
        print(f"Dataset not found at {DATASET_PATH}, generating synthetic dataset...")
        from ai.generate_dataset import generate
        generate()

    df = load_dataset(DATASET_PATH)
    y = df["is_threat"].values
    X, encoders, scaler, feature_cols = build_feature_pipeline(df, fit=True)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Train Neural Network
    model = train_neural_network(X_train, y_train, X_test, y_test)

    # Save model and feature pipeline artifacts
    with open(MODEL_PKL_PATH, "wb") as f:
        pickle.dump(model, f)

    with open(SCALER_PATH, "wb") as f:
        pickle.dump(scaler, f)

    with open(ENCODERS_PATH, "wb") as f:
        pickle.dump(encoders, f)

    print(f"Saved AI Neural Network model -> {MODEL_PKL_PATH}")
    print(f"Saved Feature Scaler         -> {SCALER_PATH}")
    print(f"Saved Categorical Encoders   -> {ENCODERS_PATH}")
    print("AI Model Training Completed Successfully!")


if __name__ == "__main__":
    main()
