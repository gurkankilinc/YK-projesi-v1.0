"""Üst telemetri kartları: Mod, İrtifa, Hız — yan yana 3 kart."""

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt
from models import FlightMode

MODE_COLORS = {
    FlightMode.YERDE:   "#555555",
    FlightMode.KALKIS:  "#f5c400",
    FlightMode.SEYIR:   "#f5c400",
    FlightMode.GOREV:   "#f5c400",
    FlightMode.EVE_DON: "#ff6600",
    FlightMode.INIS:    "#f5c400",
    FlightMode.ACIL:    "#cc0000",
}

MODE_SYMBOLS = {
    FlightMode.YERDE:   "◯",
    FlightMode.KALKIS:  "▲",
    FlightMode.SEYIR:   "►",
    FlightMode.GOREV:   "◉",
    FlightMode.EVE_DON: "◄",
    FlightMode.INIS:    "▼",
    FlightMode.ACIL:    "⚠",
}


def _make_card(title: str) -> tuple[QFrame, QLabel, QLabel]:
    """Tek bir kart oluşturur. (frame, value_label, unit_label) döndürür."""
    frame = QFrame()
    frame.setObjectName("card")
    frame.setMinimumHeight(90)

    layout = QVBoxLayout(frame)
    layout.setContentsMargins(16, 10, 16, 10)
    layout.setSpacing(4)

    lbl_title = QLabel(title.upper())
    lbl_title.setObjectName("cardTitle")

    lbl_value = QLabel("—")
    lbl_value.setObjectName("cardValue")

    lbl_unit = QLabel("")
    lbl_unit.setObjectName("cardUnit")

    layout.addWidget(lbl_title)
    layout.addWidget(lbl_value)
    layout.addWidget(lbl_unit)
    layout.addStretch()

    return frame, lbl_value, lbl_unit


class TelemetryCards(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Mod kartı
        f1, self._mod_val, self._mod_unit = _make_card("MOD")
        self._mod_val.setObjectName("modValue")

        # İrtifa kartı
        f2, self._alt_val, self._alt_unit = _make_card("İRTİFA")

        # Hız kartı
        f3, self._spd_val, self._spd_unit = _make_card("HIZ")

        for f in (f1, f2, f3):
            layout.addWidget(f, stretch=1)

    def update(self, snapshot: dict):
        mode = snapshot["mode"]
        color = MODE_COLORS.get(mode, "#f5c400")
        sym   = MODE_SYMBOLS.get(mode, "")

        self._mod_val.setText(f"{sym}  {mode.value}")
        self._mod_val.setStyleSheet(f"color: {color}; font-size: 20px; font-weight: bold;")

        self._alt_val.setText(f"{snapshot['altitude']:.1f}")
        self._alt_unit.setText("metre")

        self._spd_val.setText(f"{snapshot['speed']:.1f}")
        self._spd_unit.setText("m/s")
