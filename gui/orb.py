"""
gui/orb.py — Siri Floating Energy Waveform Widget (Final Polish)

Custom PySide6 QWidget rendering organic, flowing Bezier energy ribbons matching the visual
language of Siri reference images. Features:
    - 4 translucent flowing Bezier energy ribbons with linear color gradients (cyan -> blue -> violet -> magenta)
    - Center luminous energy concentration (soft QRadialGradient)
    - Bell-curve envelope tapering wave amplitude and opacity to 0 at both edges
    - Dynamic amplitude, phase, and frequency animation reacting across assistant states
"""

import math

from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import (
    QPainter,
    QColor,
    QPen,
    QBrush,
    QPainterPath,
    QLinearGradient,
    QRadialGradient
)


class Orb(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedSize(360, 70)
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        self.phase = 0.0
        self.amplitude = 10.0
        self.state = "idle"

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(16) # ~60 FPS

    # -------------------------------------------------------------
    # STATE SETTERS
    # -------------------------------------------------------------

    def set_state(self, state_name: str):
        state = state_name.lower().strip()
        self.state = state

        if state in ("listening", "speaking"):
            self.amplitude = 20.0
        elif state == "thinking":
            self.amplitude = 14.0
        elif state in ("idle", "success", "error"):
            self.amplitude = 6.0
        else:
            self.amplitude = 12.0

        self.update()

    def set_idle(self):
        self.set_state("idle")

    def set_listening(self):
        self.set_state("listening")

    def set_thinking(self):
        self.set_state("thinking")

    def set_observing(self):
        self.set_state("observing")

    def set_planning(self):
        self.set_state("planning")

    def set_acting(self):
        self.set_state("acting")

    def set_verifying(self):
        self.set_state("verifying")

    def set_success(self):
        self.set_state("success")

    def set_error(self):
        self.set_state("error")

    def set_speaking(self):
        self.set_state("speaking")

    # -------------------------------------------------------------
    # ANIMATION TICK
    # -------------------------------------------------------------

    def animate(self):
        speed = 0.07 if self.state in ("listening", "speaking") else (0.035 if self.state == "thinking" else 0.02)
        self.phase += speed
        if self.phase >= 1000.0:
            self.phase = 0.0
        self.update()

    # -------------------------------------------------------------
    # PAINTER DRAWING
    # -------------------------------------------------------------

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w = float(self.width())
        h = float(self.height())
        cx = w / 2.0
        cy = h / 2.0

        # 1. Soft Luminous Center Energy Concentration
        center_glow = QRadialGradient(QPointF(cx, cy), 80.0)
        center_glow.setColorAt(0.0, QColor(0, 217, 255, int(90 * (self.amplitude / 20.0))))
        center_glow.setColorAt(0.5, QColor(139, 92, 255, int(50 * (self.amplitude / 20.0))))
        center_glow.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(center_glow))
        p.drawEllipse(QPointF(cx, cy), 80.0, 30.0)

        # 2. Layered Fluid Bezier Energy Ribbons
        p.setBrush(Qt.NoBrush)

        for wave_i in range(4):
            path = QPainterPath()

            # Linear gradient along the ribbon
            grad = QLinearGradient(0, 0, w, 0)
            if self.state == "thinking":
                grad.setColorAt(0.0, QColor(139, 92, 255, 0))
                grad.setColorAt(0.2, QColor(139, 92, 255, 180))
                grad.setColorAt(0.5, QColor(217, 70, 239, 230))
                grad.setColorAt(0.8, QColor(0, 217, 255, 180))
                grad.setColorAt(1.0, QColor(0, 217, 255, 0))
            elif self.state == "error":
                grad.setColorAt(0.0, QColor(255, 59, 92, 0))
                grad.setColorAt(0.5, QColor(255, 59, 92, 240))
                grad.setColorAt(1.0, QColor(255, 59, 92, 0))
            elif self.state in ("verifying", "success"):
                grad.setColorAt(0.0, QColor(0, 245, 160, 0))
                grad.setColorAt(0.5, QColor(0, 245, 160, 240))
                grad.setColorAt(1.0, QColor(0, 217, 255, 0))
            else:
                grad.setColorAt(0.0, QColor(0, 217, 255, 0))
                grad.setColorAt(0.25, QColor(0, 217, 255, 200))
                grad.setColorAt(0.5, QColor(217, 70, 239, 240))
                grad.setColorAt(0.75, QColor(139, 92, 255, 200))
                grad.setColorAt(1.0, QColor(0, 245, 160, 0))

            pen = QPen(QBrush(grad), 3.2 - wave_i * 0.5)
            p.setPen(pen)

            phase_offset = self.phase + wave_i * 1.2
            freq = 2.0 + wave_i * 0.8
            amp = self.amplitude * (1.1 - wave_i * 0.18)

            path.moveTo(0, cy)
            steps = 40

            for i in range(1, steps + 1):
                norm_x = i / float(steps)
                x = norm_x * w
                center_env = math.sin(norm_x * math.pi) ** 2.5 # smooth tapering at both ends

                y_off = math.sin(phase_offset + norm_x * math.pi * freq) * amp * center_env
                y = cy + y_off

                if i == 1:
                    path.lineTo(x, y)
                else:
                    prev_x = ((i - 1) / float(steps)) * w
                    ctrl_x = prev_x + (x - prev_x) * 0.5
                    path.cubicTo(ctrl_x, cy + math.sin(phase_offset + ((i - 1) / float(steps)) * math.pi * freq) * amp * center_env,
                                 ctrl_x, y,
                                 x, y)

            p.drawPath(path)