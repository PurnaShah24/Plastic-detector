"""
utils.py
--------
Shared helper functions used across the backend: input validation,
CSV export for prediction history, and logging helpers.
"""

import csv
import os
from datetime import datetime


# Reasonable bounds for the NIR sensor reading, based on the observed
# hardware ranges (PP/HDPE/LDPE/PLA all fall between ~1800 and ~3900).
SENSOR_VALUE_MIN = 0
SENSOR_VALUE_MAX = 10000


def validate_sensor_value(raw_value) -> float:
    """
    Validate and normalize a raw sensor value coming from manual input or
    the serial port.

    Args:
        raw_value: The raw value (str, int, or float).

    Returns:
        A validated float sensor value.

    Raises:
        ValueError: If the value is not numeric or is out of range.
    """
    try:
        value = float(str(raw_value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"Sensor value must be numeric, got: {raw_value!r}")

    if not (SENSOR_VALUE_MIN <= value <= SENSOR_VALUE_MAX):
        raise ValueError(
            f"Sensor value {value} is out of the expected range "
            f"({SENSOR_VALUE_MIN}-{SENSOR_VALUE_MAX})."
        )
    return value


def export_history_to_csv(history: list, export_path: str) -> str:
    """
    Export prediction history to a CSV file.

    Args:
        history: List of dicts with keys 'timestamp', 'sensor_value',
                 'plastic_type', 'confidence'.
        export_path: Destination file path.

    Returns:
        The path the file was written to.

    Raises:
        ValueError: If history is empty.
    """
    if not history:
        raise ValueError("No prediction history available to export.")

    os.makedirs(os.path.dirname(os.path.abspath(export_path)), exist_ok=True)

    with open(export_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "sensor_value", "plastic_type", "confidence"])
        writer.writeheader()
        for entry in history:
            writer.writerow(entry)

    return export_path


def current_timestamp() -> str:
    """Return a human-readable timestamp string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
