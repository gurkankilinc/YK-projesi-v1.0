"""
Telemetri Worker: tick() çağırır, veriyi pyqtSignal ile ana thread'e iletir.
GUI sadece ana thread'den güncellenebileceği için direkt widget güncelleme yok.
"""

import threading
from PyQt6.QtCore import QObject, pyqtSignal

from models import Plane
from controller import MissionController
from event_log import EventLog, EventLevel

TICK_INTERVAL = 1.0
LOW_BATTERY    = 50.0
CRIT_BATTERY   = 20.0


class TelemetryWorker(QObject):
    """
    Arka plan thread'inde çalışır.
    Her tick'te telemetry_updated sinyalini ana thread'e yollar.
    Ana thread sinyali alıp widget'ları günceller — thread-safe.
    """
    telemetry_updated = pyqtSignal(dict)   # snapshot dict
    auto_event        = pyqtSignal(str)    # otomatik geçiş mesajı

    def __init__(self, plane: Plane, controller: MissionController,
                 lock: threading.Lock, event_log: EventLog):
        super().__init__()
        self.plane      = plane
        self.controller = controller
        self.lock       = lock
        self.event_log  = event_log

        self._stop      = threading.Event()
        self._thread    = None
        self._low_warn  = False
        self._crit_warn = False

    def start(self):
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2.0)

    def _loop(self):
        while not self._stop.is_set():
            with self.lock:
                msg      = self.controller.tick()
                snapshot = self._snapshot()

            if msg:
                clean = msg.replace("[OTOMATİK] ", "")
                self.event_log.add(clean, EventLevel.AUTO)
                self.auto_event.emit(clean)

            self._check_battery(snapshot["battery"])
            self.telemetry_updated.emit(snapshot)

            self._stop.wait(timeout=TICK_INTERVAL)

    def _snapshot(self) -> dict:
        return {
            "mode":           self.plane.mode,
            "altitude":       self.plane.altitude,
            "target_altitude":self.plane.target_altitude,
            "speed":          self.plane.speed,
            "latitude":       self.plane.latitude,
            "longitude":      self.plane.longitude,
            "battery":        self.plane.battery,
        }

    def _check_battery(self, bat: float):
        if bat < CRIT_BATTERY and not self._crit_warn:
            self.event_log.add(f"PİL KRİTİK: %{bat:.1f}", EventLevel.ERROR)
            self._crit_warn = True
        elif CRIT_BATTERY <= bat < LOW_BATTERY and not self._low_warn:
            self.event_log.add(f"Pil düşük: %{bat:.1f}", EventLevel.WARNING)
            self._low_warn = True
        if bat > LOW_BATTERY:
            self._low_warn = self._crit_warn = False
