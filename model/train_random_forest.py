"""
train_random_forest.py
-----------------------
Trains the FINAL production model (Random Forest Classifier) used by the
Plastic Detector application.

Steps performed:
    1. Load the dataset
    2. Encode plastic type labels
    3. Train/test split
    4. Train a Random Forest Classifier
    5. Evaluate using accuracy, precision, recall, F1, confusion matrix
    6. Plot & save feature importance and confusion matrix to model/metrics/
    7. Persist the trained model and label encoder using Joblib

Run:
    python train_random_forest.py
"""

import os
import sys
import json
import joblib
import numpy as np
import matplotlib
matplotlib.use("Agg")  # non-interactive backend, safe for headless environments
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

# Allow running this script directly (python train_random_forest.py)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from preprocessing import load_dataset, encode_labels, get_feature_matrix  # noqa: E402

# ---------------------------------------------------------------------------
# Paths (relative to this file - no hardcoded absolute paths)
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "..", "dataset", "plastic_dataset_500.csv")
METRICS_DIR = os.path.join(BASE_DIR, "metrics")
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
ENCODER_PATH = os.path.join(BASE_DIR, "label_encoder.pkl")

RANDOM_STATE = 42


def plot_confusion_matrix(cm: np.ndarray, classes: list, save_path: str) -> None:
    """Plot and save a confusion matrix heatmap."""
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(classes)))
    ax.set_yticks(range(len(classes)))
    ax.set_xticklabels(classes)
    ax.set_yticklabels(classes)
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("True Label")
    ax.set_title("Random Forest - Confusion Matrix")

    for i in range(len(classes)):
        for j in range(len(classes)):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                     color="white" if cm[i, j] > cm.max() / 2 else "black")

    fig.colorbar(im, ax=ax)
    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)


def plot_feature_importance(model: RandomForestClassifier, feature_names: list, save_path: str) -> None:
    """Plot and save feature importance bar chart."""
    importances = model.feature_importances_
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.bar(feature_names, importances, color="#3B82F6")
    ax.set_ylabel("Importance")
    ax.set_title("Random Forest - Feature Importance")
    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)


def main():
    os.makedirs(METRICS_DIR, exist_ok=True)

    print("Loading dataset...")
    df = load_dataset(DATASET_PATH)

    print("Encoding labels...")
    y, encoder = encode_labels(df, label_column="plastic_type")
    X = get_feature_matrix(df, feature_column="sensor_value")

    print("Splitting train/test sets (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    print("Training Random Forest Classifier...")
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=None,
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    print("Evaluating model...")
    y_pred = model.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    recall = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)
    cm = confusion_matrix(y_test, y_pred)
    report = classification_report(y_test, y_pred, target_names=encoder.classes_, zero_division=0)

    print("\n===== RANDOM FOREST EVALUATION =====")
    print(f"Accuracy : {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall   : {recall:.4f}")
    print(f"F1 Score : {f1:.4f}")
    print("\nClassification Report:\n", report)
    print("Confusion Matrix:\n", cm)

    # Save plots
    plot_confusion_matrix(cm, list(encoder.classes_), os.path.join(METRICS_DIR, "confusion_matrix.png"))
    plot_feature_importance(model, ["sensor_value"], os.path.join(METRICS_DIR, "feature_importance.png"))

    # Save metrics as JSON for reference / README generation
    metrics_summary = {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "confusion_matrix": cm.tolist(),
        "classes": list(encoder.classes_),
    }
    with open(os.path.join(METRICS_DIR, "random_forest_metrics.json"), "w") as f:
        json.dump(metrics_summary, f, indent=4)

    # Persist model + encoder
    joblib.dump(model, MODEL_PATH)
    joblib.dump(encoder, ENCODER_PATH)
    print(f"\nModel saved to: {MODEL_PATH}")
    print(f"Label encoder saved to: {ENCODER_PATH}")
    print(f"Metrics saved to: {METRICS_DIR}")


if __name__ == "__main__":
    main()
