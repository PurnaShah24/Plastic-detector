"""
main.py
-------
Application entry point for the Handheld Plastic Detector GUI.

Wires the presentational CustomTkinter UI (ui.py) to the backend
(backend/app.py -> PlasticDetectorApp), which in turn handles ML
inference and hardware/simulator communication.

Run:
    python main.py
"""

import os
import sys
from tkinter import filedialog, messagebox

import customtkinter as ctk
import theme
from ui import PlasticDetectorUI

# Make the backend package importable without hardcoding absolute paths
FRONTEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(FRONTEND_DIR)
BACKEND_DIR = os.path.join(PROJECT_ROOT, "backend")
sys.path.append(BACKEND_DIR)

from app import PlasticDetectorApp  # noqa: E402
from serial_reader import HardwareNotConnectedError  # noqa: E402


class PlasticDetectorController:
    """
    Glue layer between the GUI (PlasticDetectorUI) and the backend
    (PlasticDetectorApp). Keeps event-handling logic out of both the
    pure-presentation UI class and the pure-logic backend class.
    """

    def __init__(self):
        theme.apply_global_theme()

        # use_simulator=True by default so the app runs out-of-the-box
        # without physical hardware attached. Set to False and pass a
        # serial_port to use real ESP32 hardware.
        self.backend = PlasticDetectorApp(use_simulator=True)

        self.ui = PlasticDetectorUI()
        self.ui.on_read_hardware = self.handle_read_hardware
        self.ui.on_predict = self.handle_predict
        self.ui.on_clear = self.handle_clear
        self.ui.on_export = self.handle_export

        self._connect_hardware_on_start()

    # ------------------------------------------------------------------
    def _connect_hardware_on_start(self):
        connected = self.backend.connect_hardware()
        self.ui.set_hardware_status(connected)

    def handle_read_hardware(self):
        """Fetch one reading from the hardware/simulator and populate the entry."""
        try:
            if not self.backend.is_hardware_connected():
                connected = self.backend.connect_hardware()
                self.ui.set_hardware_status(connected)
                if not connected:
                    messagebox.showerror("Hardware Error", "Could not connect to hardware.")
                    return

            value = self.backend.read_hardware_value()
            self.ui.set_sensor_value(round(value, 1))
        except HardwareNotConnectedError as exc:
            self.ui.set_hardware_status(False)
            messagebox.showerror("Hardware Error", str(exc))

    def handle_predict(self, raw_value: str):
        """Run a prediction on the current sensor entry value."""
        if not raw_value or not raw_value.strip():
            messagebox.showwarning("Input Required", "Please enter or read a sensor value first.")
            return

        result = self.backend.predict(raw_value)

        if not result.get("success"):
            self.ui.show_error(result.get("error", "Unknown prediction error."))
            return

        self.ui.show_prediction(result["plastic_type"], result["confidence"])
        self.ui.add_history_entry(result["sensor_value"], result["plastic_type"])

    def handle_clear(self):
        """Clear prediction history in both backend and UI."""
        self.backend.clear_history()
        self.ui.clear_history_display()

    def handle_export(self):
        """Export prediction history to a user-chosen CSV file."""
        export_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Export Prediction History",
            initialfile="plastic_prediction_history.csv",
        )
        if not export_path:
            return

        try:
            self.backend.export_history(export_path)
            messagebox.showinfo("Export Complete", f"History exported to:\n{export_path}")
        except ValueError as exc:
            messagebox.showwarning("Nothing to Export", str(exc))
        except OSError as exc:
            messagebox.showerror("Export Failed", str(exc))

    def run(self):
        """Start the Tkinter main event loop."""
        self.ui.mainloop()


def main():
    controller = PlasticDetectorController()
    controller.run()


if __name__ == "__main__":
    main()
