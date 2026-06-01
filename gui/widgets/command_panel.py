"""Komut girişi + akan olay listesi."""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                              QLabel, QLineEdit, QPushButton, QListWidget,
                              QListWidgetItem)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont

from event_log import EventLog, EventLevel

# Olay seviyesine göre renk
LEVEL_COLORS = {
    EventLevel.INFO:    "#555555",
    EventLevel.SUCCESS: "#4caf50",
    EventLevel.WARNING: "#ff6600",
    EventLevel.ERROR:   "#cc0000",
    EventLevel.AUTO:    "#f5c400",
}


class CommandPanel(QWidget):
    command_submitted = pyqtSignal(str)   # Dışarıya komut gönderir

    def __init__(self, event_log: EventLog, parent=None):
        super().__init__(parent)
        self.event_log = event_log
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # Olay listesi başlığı
        title = QLabel("OLAY AKIŞI")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        # Olay listesi
        self._list = QListWidget()
        self._list.setObjectName("eventList")
        self._list.setFont(QFont("Consolas", 11))
        self._list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout.addWidget(self._list, stretch=1)

        # Komut girişi başlığı
        cmd_title = QLabel("KOMUT GİRİŞİ")
        cmd_title.setObjectName("sectionTitle")
        layout.addWidget(cmd_title)

        # Input + butonlar
        input_row = QHBoxLayout()
        input_row.setSpacing(6)

        self._input = QLineEdit()
        self._input.setObjectName("commandInput")
        self._input.setPlaceholderText("YKI>  komut yazın...")
        self._input.returnPressed.connect(self._send)
        input_row.addWidget(self._input, stretch=1)

        btn_send = QPushButton("GÖNDER")
        btn_send.setObjectName("btnSend")
        btn_send.clicked.connect(self._send)
        input_row.addWidget(btn_send)

        layout.addLayout(input_row)

        # Hızlı komut butonları
        quick_row = QHBoxLayout()
        quick_row.setSpacing(4)
        for label, cmd in [("YARDIM", "YARDIM"), ("DURUM", "DURUM"),
                           ("EVE_DON", "EVE_DON"), ("CIKIS", "CIKIS")]:
            btn = QPushButton(label)
            btn.setObjectName("btnHelp")
            btn.clicked.connect(lambda _, c=cmd: self.command_submitted.emit(c))
            quick_row.addWidget(btn)
        layout.addLayout(quick_row)

    def _send(self):
        text = self._input.text().strip()
        if text:
            self.command_submitted.emit(text)
            self._input.clear()

    def refresh_events(self):
        """Olay listesini EventLog'dan yenile."""
        events = self.event_log.get_all()
        self._list.clear()
        for ev in events:
            color = LEVEL_COLORS.get(ev.level, "#f5c400")
            item = QListWidgetItem(f"  {ev.time_str()}  {ev.message}")
            item.setForeground(QColor(color))
            self._list.addItem(item)
        # En alta kaydır
        self._list.scrollToBottom()
