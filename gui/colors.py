# gui/colors.py — Holographic HUD V2 Reference Palette & Design Tokens

from PySide6.QtGui import QColor

# Reference Image Palette Tokens
DARK_BG = "transparent"
PANEL_BG = "rgba(5, 11, 22, 0.45)"
CARD_BG = "rgba(0, 217, 255, 0.08)"
BORDER = "rgba(0, 217, 255, 0.22)"
TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#93C5FD"
TEXT_MUTED = "#475569"

# Core Colors matching Reference Image
HEX_CYAN = "#00D9FF"
HEX_BLUE = "#168CFF"
HEX_PURPLE = "#8B5CFF"
HEX_EMERALD = "#00F5A0"
HEX_AMBER = "#FFB020"
HEX_RED = "#FF3B5C"

# 9 Assistant State Hex Colors
HEX_IDLE = "#00D9FF"       # Electric Cyan / Arc Reactor Core
HEX_LISTENING = "#00D9FF"  # Cyan Listening Wave
HEX_THINKING = "#8B5CFF"   # Orbital Purple
HEX_OBSERVING = "#168CFF"  # Radar Scanning Blue
HEX_PLANNING = "#FFB020"   # Amber Gold Structured Arc
HEX_ACTING = "#168CFF"     # Active Cobalt Execution
HEX_VERIFYING = "#00F5A0"  # Verification Emerald
HEX_SUCCESS = "#00F5A0"    # Completion Emerald
HEX_ERROR = "#FF3B5C"      # Restrained Crimson

# PySide6 QColor Objects for Custom QPainter Rendering
COLOR_CYAN = QColor(0, 217, 255)
COLOR_BLUE = QColor(22, 140, 255)
COLOR_PURPLE = QColor(139, 92, 255)
COLOR_EMERALD = QColor(0, 245, 160)
COLOR_AMBER = QColor(255, 176, 32)
COLOR_RED = QColor(255, 59, 92)

COLOR_IDLE = COLOR_CYAN
COLOR_LISTENING = COLOR_CYAN
COLOR_THINKING = COLOR_PURPLE
COLOR_OBSERVING = COLOR_BLUE
COLOR_PLANNING = COLOR_AMBER
COLOR_ACTING = COLOR_BLUE
COLOR_VERIFYING = COLOR_EMERALD
COLOR_SUCCESS = COLOR_EMERALD
COLOR_ERROR = COLOR_RED

COLOR_GLASS_BG = QColor(5, 11, 22, 115)
COLOR_GLASS_BORDER = QColor(0, 217, 255, 55)
COLOR_CYAN_GLOW = QColor(0, 217, 255, 210)