"""
ui.py
-----
Builds the modern, dark-themed CustomTkinter interface for the
Handheld Plastic Detector application.

This module is purely presentational: it exposes a PlasticDetectorUI
class with callback hooks (on_read_hardware, on_predict, on_clear,
on_export) that main.py wires up to the backend. UI does not import or
call the backend directly, keeping frontend/backend cleanly decoupled.
"""

import customtkinter as ctk
import theme


class Card(ctk.CTkFrame):
    """A rounded 'card' container used throughout the layout for a clean,
    modern, sectioned look."""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=theme.CARD_COLOR,
            corner_radius=16,
            border_width=1,
            border_color=theme.BORDER_COLOR,
            **kwargs,
        )


class PlasticDetectorUI(ctk.CTk):
    """Main application window for the Plastic Detector GUI."""

    def __init__(self):
        super().__init__()

        # Callback hooks — wired by main.py
        self.on_read_hardware = None
        self.on_predict = None
        self.on_clear = None
        self.on_export = None

        self.title("Handheld Plastic Detector — NIR Spectroscopy")
        self.geometry("880x720")
        self.minsize(760, 640)
        self.configure(fg_color=theme.BG_COLOR)

        self._build_layout()

    # ------------------------------------------------------------------
    # Layout construction
    # ------------------------------------------------------------------
    def _build_layout(self):
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=10)

        self._build_header(container)
        self._build_status_row(container)
        self._build_reading_card(container)
        self._build_prediction_card(container)
        self._build_history_card(container)
        self._build_action_row(container)

    def _build_header(self, parent):
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", pady=(0, 16))

        title = ctk.CTkLabel(
            header,
            text="🔬  Plastic Detector using NIR",
            font=theme.font_title(),
            text_color=theme.TEXT_PRIMARY,
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Handheld NIR spectroscopy classifier — PP · HDPE · LDPE · PLA",
            font=theme.font_subtitle(),
            text_color=theme.TEXT_SECONDARY,
        )
        subtitle.pack(anchor="w", pady=(2, 0))

    def _build_status_row(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 8))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=14)

        label = ctk.CTkLabel(
            inner, text="Hardware Status", font=theme.font_section(), text_color=theme.TEXT_PRIMARY
        )
        label.pack(side="left")

        self.status_dot = ctk.CTkLabel(
            inner, text="●", font=("Segoe UI", 18), text_color=theme.DANGER_COLOR
        )
        self.status_dot.pack(side="right", padx=(0, 6))

        self.status_label = ctk.CTkLabel(
            inner, text="Disconnected", font=theme.font_body(), text_color=theme.TEXT_SECONDARY
        )
        self.status_label.pack(side="right", padx=(0, 6))

    def _build_reading_card(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 8))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=16)

        label = ctk.CTkLabel(
            inner, text="Sensor Reading", font=theme.font_section(), text_color=theme.TEXT_PRIMARY
        )
        label.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        self.sensor_entry = ctk.CTkEntry(
            inner,
            placeholder_text="e.g. 2475",
            font=theme.font_reading(),
            height=56,
            corner_radius=12,
            fg_color=theme.BG_COLOR,
            border_color=theme.BORDER_COLOR,
            justify="center",
        )
        self.sensor_entry.grid(row=1, column=0, sticky="ew", padx=(0, 12), ipady=4)

        self.read_hw_button = ctk.CTkButton(
            inner,
            text="⚡ Read From Hardware",
            font=theme.font_button(),
            height=56,
            corner_radius=12,
            fg_color=theme.ACCENT_PRIMARY,
            hover_color=theme.ACCENT_PRIMARY_HOVER,
            command=self._handle_read_hardware,
        )
        self.read_hw_button.grid(row=1, column=1, sticky="ew")

        inner.grid_columnconfigure(0, weight=2)
        inner.grid_columnconfigure(1, weight=1)

    def _build_prediction_card(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 8))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=18)

        left = ctk.CTkFrame(inner, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(
            left, text="Prediction", font=theme.font_section(), text_color=theme.TEXT_SECONDARY
        ).pack(anchor="w")

        self.prediction_label = ctk.CTkLabel(
            left, text="—", font=theme.font_prediction(), text_color=theme.TEXT_PRIMARY
        )
        self.prediction_label.pack(anchor="w", pady=(4, 0))

        right = ctk.CTkFrame(inner, fg_color="transparent")
        right.pack(side="right", fill="y")

        ctk.CTkLabel(
            right, text="Confidence", font=theme.font_section(), text_color=theme.TEXT_SECONDARY
        ).pack(anchor="e")

        self.confidence_label = ctk.CTkLabel(
            right, text="--%", font=theme.font_confidence(), text_color=theme.TEXT_PRIMARY
        )
        self.confidence_label.pack(anchor="e", pady=(4, 0))

    def _build_history_card(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 8))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", padx=20, pady=16)

        ctk.CTkLabel(
            inner, text="Prediction History", font=theme.font_section(), text_color=theme.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 8))

        self.history_scroll = ctk.CTkScrollableFrame(
            inner, fg_color=theme.BG_COLOR, corner_radius=12, height=90
        )
        self.history_scroll.pack(fill="both")

        self.empty_history_label = ctk.CTkLabel(
            self.history_scroll,
            text="No predictions yet — take a reading to get started.",
            font=theme.font_body(),
            text_color=theme.TEXT_MUTED,
        )
        self.empty_history_label.pack(pady=20)

    def _build_action_row(self, parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x")

        self.predict_button = ctk.CTkButton(
            row,
            text="🔍  Predict",
            font=theme.font_button(),
            height=70,
            corner_radius=14,
            fg_color=theme.SUCCESS_COLOR,
            hover_color="#16A34A",
            command=self._handle_predict,
        )
        self.predict_button.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.clear_button = ctk.CTkButton(
            row,
            text="🗑  Clear",
            font=theme.font_button(),
            height=70,
            corner_radius=14,
            fg_color=theme.CARD_COLOR_HOVER,
            hover_color=theme.BORDER_COLOR,
            text_color=theme.TEXT_PRIMARY,
            command=self._handle_clear,
        )
        self.clear_button.pack(side="left", fill="x", expand=True, padx=8)

        self.export_button = ctk.CTkButton(
            row,
            text="📤  Export History",
            font=theme.font_button(),
            height=70,
            corner_radius=14,
            fg_color=theme.ACCENT_PRIMARY,
            hover_color=theme.ACCENT_PRIMARY_HOVER,
            command=self._handle_export,
        )
        self.export_button.pack(side="left", fill="x", expand=True, padx=(8, 0))

    # ------------------------------------------------------------------
    # Internal handlers — delegate to callbacks set by main.py
    # ------------------------------------------------------------------
    def _handle_read_hardware(self):
        if self.on_read_hardware:
            self.on_read_hardware()

    def _handle_predict(self):
        if self.on_predict:
            self.on_predict(self.sensor_entry.get())

    def _handle_clear(self):
        if self.on_clear:
            self.on_clear()

    def _handle_export(self):
        if self.on_export:
            self.on_export()

    # ------------------------------------------------------------------
    # Public update methods — called by main.py after backend operations
    # ------------------------------------------------------------------
    def set_hardware_status(self, connected: bool):
        """Update the hardware connection status indicator."""
        if connected:
            self.status_dot.configure(text_color=theme.SUCCESS_COLOR)
            self.status_label.configure(text="Connected", text_color=theme.TEXT_PRIMARY)
        else:
            self.status_dot.configure(text_color=theme.DANGER_COLOR)
            self.status_label.configure(text="Disconnected", text_color=theme.TEXT_SECONDARY)

    def set_sensor_value(self, value):
        """Populate the sensor reading entry with a value (e.g. from hardware)."""
        self.sensor_entry.delete(0, "end")
        self.sensor_entry.insert(0, str(value))

    def show_prediction(self, plastic_type: str, confidence: float):
        """Display a prediction result with plastic-specific color coding."""
        color = theme.get_plastic_color(plastic_type)
        self.prediction_label.configure(text=plastic_type, text_color=color)
        self.confidence_label.configure(text=f"{confidence:.2f}%", text_color=color)

    def show_error(self, message: str):
        """Show an inline error state in the prediction area."""
        self.prediction_label.configure(text="Error", text_color=theme.DANGER_COLOR)
        self.confidence_label.configure(text="--%", text_color=theme.TEXT_SECONDARY)
        self._flash_status_message(message, error=True)

    def _flash_status_message(self, message: str, error: bool = False):
        """Briefly show a status message (used for errors/info) above the action row."""
        color = theme.DANGER_COLOR if error else theme.SUCCESS_COLOR
        if hasattr(self, "_flash_label") and self._flash_label.winfo_exists():
            self._flash_label.destroy()

        self._flash_label = ctk.CTkLabel(
            self, text=message, font=theme.font_body(), text_color=color
        )
        self._flash_label.place(relx=0.5, rely=0.97, anchor="s")
        self.after(3000, lambda: self._flash_label.destroy() if self._flash_label.winfo_exists() else None)

    def add_history_entry(self, sensor_value, plastic_type: str):
        """Prepend a new entry ('value → type') to the history list."""
        if self.empty_history_label.winfo_exists():
            self.empty_history_label.destroy()

        color = theme.get_plastic_color(plastic_type)
        entry_frame = ctk.CTkFrame(self.history_scroll, fg_color=theme.CARD_COLOR, corner_radius=8)
        entry_frame.pack(fill="x", pady=4, padx=2)

        ctk.CTkLabel(
            entry_frame, text=f"{sensor_value}", font=theme.font_body(), text_color=theme.TEXT_SECONDARY
        ).pack(side="left", padx=(12, 4), pady=8)

        ctk.CTkLabel(
            entry_frame, text="→", font=theme.font_body(), text_color=theme.TEXT_MUTED
        ).pack(side="left", padx=4)

        ctk.CTkLabel(
            entry_frame, text=plastic_type, font=theme.font_button(), text_color=color
        ).pack(side="left", padx=4, pady=8)

        # Move the newest entry to the top of the scroll frame
        entry_frame.pack_configure(before=self.history_scroll.winfo_children()[0]
                                    if len(self.history_scroll.winfo_children()) > 1 else None)

    def clear_history_display(self):
        """Remove all entries from the visible history list."""
        for widget in self.history_scroll.winfo_children():
            widget.destroy()

        self.empty_history_label = ctk.CTkLabel(
            self.history_scroll,
            text="No predictions yet — take a reading to get started.",
            font=theme.font_body(),
            text_color=theme.TEXT_MUTED,
        )
        self.empty_history_label.pack(pady=20)

        self.prediction_label.configure(text="—", text_color=theme.TEXT_PRIMARY)
        self.confidence_label.configure(text="--%", text_color=theme.TEXT_PRIMARY)
