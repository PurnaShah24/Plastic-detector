"""
app.py
------
Main backend facade for the Plastic Detector application.

This module exposes a single `PlasticDetectorApp` class that the GUI
(frontend/main.py) talks to. It combines:
    - PredictionService  (backend/predictor.py)  -> ML inference
    - SerialReader / FakeSerialSimulator (backend/serial_reader.py) -> hardware I/O
    - utils (backend/utils.py)  -> validation & history export

Keeping this orchestration in the backend package keeps the frontend
completely decoupled from ML and hardware concerns.
"""

import os
import sys

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BACKEND_DIR)

from predictor import PredictionService  # noqa: E402
from serial_reader import SerialReader, FakeSerialSimulator, HardwareNotConnectedError  # noqa: E402
from utils import export_history_to_csv, current_timestamp  # noqa: E402


class PlasticDetectorApp:
    """
    Central backend controller for the Plastic Detector software.

    Usage:
        app = PlasticDetectorApp(use_simulator=True)
        app.connect_hardware()
        reading = app.read_hardware_value()
        result = app.predict(reading)
    """

    def __init__(self, use_simulator: bool = True, serial_port: str = None, baudrate: int = 115200):
        """
        Args:
            use_simulator: If True, use FakeSerialSimulator instead of real hardware.
            serial_port: Serial port name for real hardware (ignored if use_simulator=True).
            baudrate: Baud rate for real hardware connection.
        """
        self.prediction_service = PredictionService()
        self.history = []

        self.use_simulator = use_simulator
        if use_simulator:
            self.hardware = FakeSerialSimulator()
        else:
            if not serial_port:
                raise ValueError("serial_port must be provided when use_simulator=False")
            self.hardware = SerialReader(port=serial_port, baudrate=baudrate)

    # ------------------------------------------------------------------
    # Hardware connection management
    # ------------------------------------------------------------------
    def connect_hardware(self) -> bool:
        """Connect to the hardware (real or simulated). Returns True on success."""
        try:
            self.hardware.connect()
            return True
        except HardwareNotConnectedError:
            return False

    def disconnect_hardware(self) -> None:
        """Disconnect from the hardware."""
        self.hardware.disconnect()

    def is_hardware_connected(self) -> bool:
        """Return True if the hardware/simulator is currently connected."""
        return self.hardware.is_connected()

    def read_hardware_value(self) -> float:
        """
        Read one sensor value from the hardware or simulator.

        Returns:
            The raw sensor value.

        Raises:
            HardwareNotConnectedError: If hardware is unavailable.
        """
        return self.hardware.read_sensor_value()

    # ------------------------------------------------------------------
    # Prediction
    # ------------------------------------------------------------------
    def predict(self, sensor_value) -> dict:
        """
        Run a prediction on a sensor value and append it to history on success.

        Args:
            sensor_value: Raw sensor reading (manual input or from hardware).

        Returns:
            The prediction result dict from PredictionService.
        """
        result = self.prediction_service.predict_from_value(sensor_value)

        if result.get("success"):
            self.history.append({
                "timestamp": current_timestamp(),
                "sensor_value": result["sensor_value"],
                "plastic_type": result["plastic_type"],
                "confidence": result["confidence"],
            })

        return result

    # ------------------------------------------------------------------
    # History management
    # ------------------------------------------------------------------
    def clear_history(self) -> None:
        """Clear the prediction history."""
        self.history = []

    def export_history(self, export_path: str) -> str:
        """
        Export the prediction history to a CSV file.

        Args:
            export_path: Destination CSV path.

        Returns:
            The path the file was written to.
        """
        return export_history_to_csv(self.history, export_path)
