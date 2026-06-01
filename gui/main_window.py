"""
Ana pencere: tüm widget'ları bir araya getirir.
Layout: üst kartlar → pil bar → orta (harita | grafik) → alt (log | komut)
"""

import threading
import time

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                              QLabel, QProgressBar, QFrame, QSplitter)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from models import Plane
from parser import CommandParser, ParseError
from controller import MissionController, TransitionError
from event_log import EventLog, EventLevel
from gui.telemetry_worker import TelemetryWorker
from gui.widgets.telemetry_cards import TelemetryCards
from gui.widgets.map_widget import MapWidget
from gui.widgets.altitude_chart import AltitudeChart
from gui.widgets.command_panel import CommandPanel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YKI — Yer Kontrol İstasyonu v1.0")
        self.setMinimumSize(920, 640)
        self.resize(1060, 700)

        # --- Backend ---
        self.plane      = Plane()
        self.parser     = CommandParser()
        self.controller = MissionController(self.plane)
        self.lock       = threading.Lock()
        self.event_log  = EventLog(capacity=50)

        # --- Worker ---
        self.worker = TelemetryWorker(
            self.plane, self.controller, self.lock, self.event_log)
        self.worker.telemetry_updated.connect(self._on_telemetry)

        # --- UI ---
        self._build_ui()
        self._apply_styles()

        # --- Başlat ---
        self.event_log.add("Sistem başlatıldı. Komut girebilirsiniz.", EventLevel.INFO)
        self.worker.start()

    # ============================================================
    # UI KURULUMU
    # ============================================================

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(10, 8, 10, 8)
        root.setSpacing(8)

        # -- Başlık çubuğu --
        title_bar = QWidget()
        title_bar.setObjectName("titleBar")
        tb_layout = QHBoxLayout(title_bar)
        tb_layout.setContentsMargins(8, 4, 8, 4)
        lbl_title = QLabel("◉  YKI  v1.0")
        lbl_title.setObjectName("titleText")
        lbl_sub = QLabel("YER KONTROL İSTASYONU  |  SIMÜLASYON MODU")
        lbl_sub.setObjectName("subtitleText")
        self._lbl_clock = QLabel("")
        self._lbl_clock.setObjectName("subtitleText")
        tb_layout.addWidget(lbl_title)
        tb_layout.addWidget(lbl_sub)
        tb_layout.addStretch()
        tb_layout.addWidget(self._lbl_clock)
        root.addWidget(title_bar)

        # -- Üst telemetri kartları --
        self._cards = TelemetryCards()
        root.addWidget(self._cards)

        # -- Pil bar --
        self._battery_bar = QProgressBar()
        self._battery_bar.setObjectName("batteryBar")
        self._battery_bar.setRange(0, 100)
        self._battery_bar.setValue(100)
        self._battery_bar.setFormat("PİL  %p%")
        self._battery_bar.setFixedHeight(22)
        root.addWidget(self._battery_bar)

        # -- Orta: harita | grafik --
        mid_splitter = QSplitter(Qt.Orientation.Horizontal)
        mid_splitter.setChildrenCollapsible(False)

        self._map   = MapWidget()
        self._chart = AltitudeChart()

        mid_splitter.addWidget(self._map)
        mid_splitter.addWidget(self._chart)
        mid_splitter.setSizes([420, 540])
        root.addWidget(mid_splitter, stretch=2)

        # -- Alt: olay log | komut --
        bot_splitter = QSplitter(Qt.Orientation.Horizontal)
        bot_splitter.setChildrenCollapsible(False)

        self._cmd_panel = CommandPanel(self.event_log)
        self._cmd_panel.command_submitted.connect(self._on_command)

        bot_splitter.addWidget(self._cmd_panel)
        bot_splitter.setSizes([1000])
        root.addWidget(bot_splitter, stretch=1)

        # Saat güncelleme timer'ı (1s)
        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._tick_clock)
        self._clock_timer.start(1000)
        self._tick_clock()

    def _apply_styles(self):
        import os
        qss_path = os.path.join(os.path.dirname(__file__), "styles.qss")
        try:
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        except FileNotFoundError:
            pass

    # ============================================================
    # SLOTLAR
    # ============================================================

    def _on_telemetry(self, snapshot: dict):
        """TelemetryWorker'dan gelen sinyal — ana thread'de çalışır."""
        self._cards.update(snapshot)
        self._map.update_position(snapshot["latitude"], snapshot["longitude"])
        self._chart.add_point(snapshot["altitude"])
        self._update_battery(snapshot["battery"])
        self._cmd_panel.refresh_events()

    def _update_battery(self, bat: float):
        self._battery_bar.setValue(int(bat))
        if bat < 20:
            self._battery_bar.setObjectName("batteryBarCritical")
        elif bat < 50:
            self._battery_bar.setObjectName("batteryBarLow")
        else:
            self._battery_bar.setObjectName("batteryBar")
        self._battery_bar.style().unpolish(self._battery_bar)
        self._battery_bar.style().polish(self._battery_bar)

    def _on_command(self, raw: str):
        """Komut panelinden gelen komut."""
        try:
            cmd = self.parser.parse(raw)
            with self.lock:
                result = self.controller.execute(cmd)

            if result.should_exit:
                self.event_log.add("Çıkış komutu alındı.", EventLevel.INFO)
                self._cmd_panel.refresh_events()
                self.close()
                return

            self.event_log.add(
                f"'{raw.upper()}' → {result.message}", EventLevel.SUCCESS)

        except ParseError as e:
            self.event_log.add(f"Sözdizimi: {e}", EventLevel.ERROR)
        except TransitionError as e:
            self.event_log.add(f"Geçersiz: {e}", EventLevel.ERROR)
        except Exception as e:
            self.event_log.add(f"Hata: {e}", EventLevel.ERROR)

        self._cmd_panel.refresh_events()

    def _tick_clock(self):
        self._lbl_clock.setText(time.strftime("%H:%M:%S"))

    # ============================================================
    # KAPANIŞ
    # ============================================================

    def closeEvent(self, event):
        self.worker.stop()
        super().closeEvent(event)
