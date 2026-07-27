"""
model/predictor.py
-------------------
Low-level prediction wrapper around the trained Random Forest model.

This module is intentionally kept separate from backend/predictor.py:
    - model/predictor.py    -> loads model.pkl / label_encoder.pkl and runs
                                raw inference (no business logic).
    - backend/predictor.py  -> application-facing layer used by the GUI,
                                adds validation, confidence formatting, etc.
"""

import os
import joblib
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
DEFAULT_ENCODER_PATH = os.path.join(BASE_DIR, "label_encoder.pkl")


class PlasticModelPredictor:
    """Loads the trained Random Forest model and label encoder, and exposes
    a simple predict() interface for single sensor readings."""

    def __init__(self, model_path: str = DEFAULT_MODEL_PATH, encoder_path: str = DEFAULT_ENCODER_PATH):
        """
        Args:
            model_path: Path to the trained model .pkl file.
            encoder_path: Path to the fitted LabelEncoder .pkl file.

        Raises:
            FileNotFoundError: If either file does not exist.
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Model file not found at '{model_path}'. Run train_random_forest.py first."
            )
        if not os.path.exists(encoder_path):
            raise FileNotFoundError(
                f"Label encoder not found at '{encoder_path}'. Run train_random_forest.py first."
            )

        self.model = joblib.load(model_path)
        self.encoder = joblib.load(encoder_path)

    def predict(self, sensor_value: float) -> dict:
        """
        Predict the plastic type for a single sensor reading.

        Args:
            sensor_value: Raw NIR sensor reading (numeric).

        Returns:
            dict with keys:
                'plastic_type' (str)
                'confidence'   (float, 0-100)
                'probabilities' (dict of class -> probability percentage)
        """
        sensor_value = float(sensor_value)
        X = np.array([[sensor_value]])

        prediction_encoded = self.model.predict(X)[0]
        probabilities = self.model.predict_proba(X)[0]

        plastic_type = self.encoder.inverse_transform([prediction_encoded])[0]
        confidence = float(np.max(probabilities) * 100)

        class_probabilities = {
            cls: round(float(prob) * 100, 2)
            for cls, prob in zip(self.encoder.classes_, probabilities)
        }

        return {
            "plastic_type": str(plastic_type),
            "confidence": round(confidence, 2),
            "probabilities": class_probabilities,
        }
