"""
serial_reader.py
-----------------
Handles communication with the ESP32 / NIR hardware over a serial (USB)
connection. If no hardware is connected, a FakeSerialSimulator is provided
so the rest of the software stack (backend + GUI) can be developed and
demoed without physical hardware.

Expected hardware protocol:
    The ESP32 is expected to send a single processed integer/float sensor
    reading per line over serial, e.g.:
        2475\n
        3672\n
"""

import random
import time

try:
    import serial  # pyserial
    import serial.tools.list_ports
    PYSERIAL_AVAILABLE = True
except ImportError:
    PYSERIAL_AVAILABLE = False


class HardwareNotConnectedError(Exception):
    """Raised when the serial port cannot be opened or read from."""
    pass


class SerialReader:
    """Reads sensor readings from a real ESP32 device over a serial port."""

    def __init__(self, port: str, baudrate: int = 115200, timeout: float = 2.0):
        """
        Args:
            port: Serial port name (e.g. 'COM3' on Windows, '/dev/ttyUSB0' on Linux).
            baudrate: Baud rate configured on the ESP32 firmware.
            timeout: Read timeout in seconds.
        """
        if not PYSERIAL_AVAILABLE:
            raise ImportError("pyserial is not installed. Run: pip install pyserial")

        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.connection = None

    def connect(self) -> None:
        """Open the serial connection to the hardware."""
        try:
            self.connection = serial.Serial(self.port, self.baudrate, timeout=self.timeout)
            time.sleep(2)  # allow ESP32 to reset after opening the port
        except Exception as exc:
            raise HardwareNotConnectedError(f"Could not connect to {self.port}: {exc}")

    def disconnect(self) -> None:
        """Close the serial connection."""
        if self.connection and self.connection.is_open:
            self.connection.close()

    def is_connected(self) -> bool:
        """Return True if the serial connection is open."""
        return self.connection is not None and self.connection.is_open

    def read_sensor_value(self) -> float:
        """
        Read a single sensor value from the hardware.

        Returns:
            The parsed float sensor value.

        Raises:
            HardwareNotConnectedError: If not connected or read fails.
        """
        if not self.is_connected():
            raise HardwareNotConnectedError("Serial connection is not open.")

        try:
            self.connection.reset_input_buffer()
            line = self.connection.readline().decode("utf-8", errors="ignore").strip()
            if not line:
                raise HardwareNotConnectedError("No data received from hardware (timeout).")
            return float(line)
        except (ValueError, UnicodeDecodeError) as exc:
            raise HardwareNotConnectedError(f"Malformed data from hardware: {exc}")

    @staticmethod
    def list_available_ports() -> list:
        """Return a list of available serial port device names."""
        if not PYSERIAL_AVAILABLE:
            return []
        return [p.device for p in serial.tools.list_ports.comports()]


class FakeSerialSimulator:
    """
    Simulates an ESP32 + NIR hardware sensor when physical hardware is not
    available (e.g. for GUI development, demos, or testing).

    Generates plausible sensor readings drawn from the same value ranges
    observed on real hardware.
    """

    PLASTIC_RANGES = {
        "PP": (3600, 3830),
        "HDPE": (1860, 2050),
        "LDPE": (2360, 2600),
        "PLA": (2750, 2950),
    }

    def __init__(self, seed: int = None):
        self._connected = False
        if seed is not None:
            random.seed(seed)

    def connect(self) -> None:
        """Simulate opening a connection (always succeeds)."""
        self._connected = True

    def disconnect(self) -> None:
        """Simulate closing a connection."""
        self._connected = False

    def is_connected(self) -> bool:
        return self._connected

    def read_sensor_value(self, plastic_type: str = None) -> float:
        """
        Generate a simulated sensor reading.

        Args:
            plastic_type: Optional plastic type key to bias the simulated
                          reading toward a specific class range. If None,
                          a random plastic type is chosen.

        Returns:
            A simulated float sensor reading.
        """
        if not self._connected:
            raise HardwareNotConnectedError("Simulator is not connected. Call connect() first.")

        if plastic_type is None:
            plastic_type = random.choice(list(self.PLASTIC_RANGES.keys()))

        low, high = self.PLASTIC_RANGES.get(plastic_type, (2000, 3000))
        return round(random.uniform(low, high), 1)
