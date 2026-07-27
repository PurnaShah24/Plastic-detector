"""
theme.py
--------
Centralized color palette, fonts, and styling constants for the modern
dark-themed CustomTkinter GUI. Keeping styling in one place makes it easy
to keep the interface visually consistent and simple to re-theme.
"""

import customtkinter as ctk

# ---------------------------------------------------------------------------
# Global appearance
# ---------------------------------------------------------------------------
APPEARANCE_MODE = "dark"
COLOR_THEME = "blue"

# ---------------------------------------------------------------------------
# Base palette (modern dark UI)
# ---------------------------------------------------------------------------
BG_COLOR = "#0F1117"
CARD_COLOR = "#181B24"
CARD_COLOR_HOVER = "#1F2330"
BORDER_COLOR = "#2A2E3A"

TEXT_PRIMARY = "#F5F6FA"
TEXT_SECONDARY = "#9CA3AF"
TEXT_MUTED = "#6B7280"

ACCENT_PRIMARY = "#6366F1"      # indigo accent for primary buttons
ACCENT_PRIMARY_HOVER = "#4F46E5"

SUCCESS_COLOR = "#22C55E"
DANGER_COLOR = "#EF4444"
WARNING_COLOR = "#F59E0B"

# ---------------------------------------------------------------------------
# Plastic type -> brand color mapping (as requested)
# ---------------------------------------------------------------------------
PLASTIC_COLORS = {
    "PP": "#3B82F6",     # Blue
    "HDPE": "#22C55E",   # Green
    "LDPE": "#F97316",   # Orange
    "PLA": "#A855F7",    # Purple
}

PLASTIC_COLORS_HOVER = {
    "PP": "#2563EB",
    "HDPE": "#16A34A",
    "LDPE": "#EA580C",
    "PLA": "#9333EA",
}

# ---------------------------------------------------------------------------
# Fonts
# ---------------------------------------------------------------------------
FONT_FAMILY = "Segoe UI"


def font_title():
    return ctk.CTkFont(family=FONT_FAMILY, size=26, weight="bold")


def font_subtitle():
    return ctk.CTkFont(family=FONT_FAMILY, size=14)


def font_section():
    return ctk.CTkFont(family=FONT_FAMILY, size=15, weight="bold")


def font_reading():
    return ctk.CTkFont(family=FONT_FAMILY, size=30, weight="bold")


def font_prediction():
    return ctk.CTkFont(family=FONT_FAMILY, size=34, weight="bold")


def font_confidence():
    return ctk.CTkFont(family=FONT_FAMILY, size=18, weight="bold")


def font_body():
    return ctk.CTkFont(family=FONT_FAMILY, size=13)


def font_button():
    return ctk.CTkFont(family=FONT_FAMILY, size=14, weight="bold")


def get_plastic_color(plastic_type: str) -> str:
    """Return the brand color for a plastic type, defaulting to accent color."""
    return PLASTIC_COLORS.get(plastic_type, ACCENT_PRIMARY)


def get_plastic_hover_color(plastic_type: str) -> str:
    """Return the hover color for a plastic type, defaulting to accent hover."""
    return PLASTIC_COLORS_HOVER.get(plastic_type, ACCENT_PRIMARY_HOVER)


def apply_global_theme() -> None:
    """Apply the global CustomTkinter appearance settings."""
    ctk.set_appearance_mode(APPEARANCE_MODE)
    ctk.set_default_color_theme(COLOR_THEME)
