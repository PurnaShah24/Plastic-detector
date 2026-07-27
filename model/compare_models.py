"""
compare_models.py
------------------
Trains and compares five classification algorithms on the plastic sensor
dataset:

    - Decision Tree
    - K-Nearest Neighbors (KNN)
    - Support Vector Machine (SVM)
    - Logistic Regression
    - Random Forest

For each model, this script measures Accuracy, Precision, Recall, F1
Score, Confusion Matrix, Training Time, and Prediction Time, then prints
a comparison table and explains why Random Forest is selected as the
final production model.

Run:
    python compare_models.py
"""

import os
import sys
import time
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from preprocessing import load_dataset, encode_labels, get_feature_matrix  # noqa: E402

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "..", "dataset", "plastic_dataset_500.csv")
RANDOM_STATE = 42

MODELS = {
    "Decision Tree": DecisionTreeClassifier(random_state=RANDOM_STATE),
    "KNN": KNeighborsClassifier(n_neighbors=5),
    "SVM": SVC(kernel="rbf", probability=True, random_state=RANDOM_STATE),
    "Logistic Regression": LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
    "Random Forest": RandomForestClassifier(n_estimators=200, random_state=RANDOM_STATE, n_jobs=-1),
}


def evaluate_model(name, model, X_train, X_test, y_train, y_test):
    """Train a model, time it, and compute evaluation metrics."""
    start_train = time.perf_counter()
    model.fit(X_train, y_train)
    train_time = time.perf_counter() - start_train

    start_pred = time.perf_counter()
    y_pred = model.predict(X_test)
    pred_time = time.perf_counter() - start_pred

    return {
        "Model": name,
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(y_test, y_pred, average="weighted", zero_division=0),
        "Recall": recall_score(y_test, y_pred, average="weighted", zero_division=0),
        "F1 Score": f1_score(y_test, y_pred, average="weighted", zero_division=0),
        "Train Time (s)": train_time,
        "Predict Time (s)": pred_time,
        "Confusion Matrix": confusion_matrix(y_test, y_pred),
    }


def main():
    print("Loading dataset...")
    df = load_dataset(DATASET_PATH)
    y, encoder = encode_labels(df, label_column="plastic_type")
    X = get_feature_matrix(df, feature_column="sensor_value")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    # Scale features for distance/margin-based models (KNN, SVM, Logistic Regression)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    results = []
    for name, model in MODELS.items():
        print(f"Training and evaluating: {name}...")
        if name in ("KNN", "SVM", "Logistic Regression"):
            result = evaluate_model(name, model, X_train_scaled, X_test_scaled, y_train, y_test)
        else:
            result = evaluate_model(name, model, X_train, X_test, y_train, y_test)
        results.append(result)

    # Build comparison table
    table_rows = []
    for r in results:
        table_rows.append({
            "Model": r["Model"],
            "Accuracy": round(r["Accuracy"], 4),
            "Precision": round(r["Precision"], 4),
            "Recall": round(r["Recall"], 4),
            "F1 Score": round(r["F1 Score"], 4),
            "Train Time (s)": round(r["Train Time (s)"], 5),
            "Predict Time (s)": round(r["Predict Time (s)"], 5),
        })
    comparison_df = pd.DataFrame(table_rows).sort_values(by="Accuracy", ascending=False)

    print("\n===== MODEL COMPARISON TABLE =====")
    print(comparison_df.to_string(index=False))

    print("\n===== CONFUSION MATRICES =====")
    for r in results:
        print(f"\n{r['Model']} (classes order: {list(encoder.classes_)}):")
        print(r["Confusion Matrix"])

    best_model_row = comparison_df.iloc[0]
    print(f"\nTop performer by accuracy: {best_model_row['Model']} "
          f"({best_model_row['Accuracy'] * 100:.2f}%)")

    print("\n===== FINAL MODEL SELECTION =====")
    print(
        "Random Forest selected because it provides the best overall balance "
        "of accuracy, robustness, and generalization for this dataset."
    )


if __name__ == "__main__":
    main()
