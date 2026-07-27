"""
backend/predictor.py
---------------------
Application-facing prediction service used by the GUI.

Wraps model.predictor.PlasticModelPredictor and adds:
    - input validation
    - consistent error handling
    - a simple, GUI-friendly response format
"""

import os
import sys
import importlib.util

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
MODEL_DIR = os.path.join(PROJECT_ROOT, "model")

from utils import validate_sensor_value  # noqa: E402


def _load_model_predictor_class():
    """
    Dynamically load model/predictor.py under a distinct module name
    (model_predictor_module) to avoid a naming collision with this file
    (backend/predictor.py), since both would otherwise register as the
    top-level module 'predictor' when imported via sys.path.
    """
    module_path = os.path.join(MODEL_DIR, "predictor.py")
    spec = importlib.util.spec_from_file_location("model_predictor_module", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.PlasticModelPredictor


PlasticModelPredictor = _load_model_predictor_class()


class PredictionService:
    """High-level prediction service consumed by the GUI layer."""

    def __init__(self):
        """
        Initialize the prediction service by loading the trained model.

        Raises:
            FileNotFoundError: If the model/encoder files are missing.
        """
        self._model_predictor = PlasticModelPredictor()

    def predict_from_value(self, sensor_value) -> dict:
        """
        Validate a raw sensor value and return a prediction.

        Args:
            sensor_value: Raw sensor reading (str, int, or float).

        Returns:
            dict with keys: 'success', 'plastic_type', 'confidence',
            'probabilities', 'sensor_value', and optionally 'error'.
        """
        try:
            validated_value = validate_sensor_value(sensor_value)
        except ValueError as exc:
            return {"success": False, "error": str(exc)}

        try:
            result = self._model_predictor.predict(validated_value)
        except Exception as exc:
            return {"success": False, "error": f"Prediction failed: {exc}"}

        return {
            "success": True,
            "sensor_value": validated_value,
            "plastic_type": result["plastic_type"],
            "confidence": result["confidence"],
            "probabilities": result["probabilities"],
        }
