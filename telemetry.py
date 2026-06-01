"""
YKİ (Yer Kontrol İstasyonu) - Faz 5 (güncellenmiş)
Telemetri servisi: tick() çağrılarını UIRenderer ve EventLog ile entegre eder.

Faz 4'teki versiyondan farkı:
- Panel çizimi UIRenderer'a delege edildi (Single Responsibility)
- Otomatik geçişler EventLog'a kaydediliyor (kalıcı akış)
- Düşük pil uyarıları otomatik üretiliyor
"""

import threading
import time
from typing import Optional

from models import Plane, FlightMode
from controller import MissionController
from ui_renderer import UIRenderer
from event_log import EventLog, EventLevel


TICK_INTERVAL_SECONDS = 1.0
LOW_BATTERY_THRESHOLD = 50.0
CRITICAL_BATTERY_THRESHOLD = 20.0


class TelemetryService:
    """
    Arka planda saniyede bir tick() çağıran ve paneli güncelleyen thread.
    """
    
    def __init__(
        self,
        plane: Plane,
        controller: MissionController,
        lock: threading.Lock,
        renderer: UIRenderer,
        event_log: EventLog
    ):
        self.plane = plane
        self.controller = controller
        self.lock = lock
        self.renderer = renderer
        self.event_log = event_log
        
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        
        self._low_battery_warned = False
        self._critical_battery_warned = False
    
    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
    
    def stop(self) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
    
    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            with self.lock:
                auto_msg = self.controller.tick()
                snapshot = self._take_snapshot()
            
            if auto_msg:
                clean_msg = auto_msg.replace("[OTOMATİK] ", "")
                self.event_log.add(clean_msg, EventLevel.AUTO)
            
            self._check_battery_warnings(snapshot["battery"])
            
            self.renderer.render_panel(snapshot)
            
            if self._stop_event.wait(timeout=TICK_INTERVAL_SECONDS):
                break
    
    def _take_snapshot(self) -> dict:
        return {
            "mode": self.plane.mode,
            "altitude": self.plane.altitude,
            "target_altitude": self.plane.target_altitude,
            "speed": self.plane.speed,
            "latitude": self.plane.latitude,
            "longitude": self.plane.longitude,
            "battery": self.plane.battery,
        }
    
    def _check_battery_warnings(self, battery: float) -> None:
        if battery < CRITICAL_BATTERY_THRESHOLD and not self._critical_battery_warned:
            self.event_log.add(
                f"PİL KRİTİK: %{battery:.1f} - Acil iniş önerilir!",
                EventLevel.ERROR
            )
            self._critical_battery_warned = True
        elif (battery < LOW_BATTERY_THRESHOLD and
              battery >= CRITICAL_BATTERY_THRESHOLD and
              not self._low_battery_warned):
            self.event_log.add(
                f"Pil seviyesi düşük: %{battery:.1f}",
                EventLevel.WARNING
            )
            self._low_battery_warned = True
        
        if battery > LOW_BATTERY_THRESHOLD:
            self._low_battery_warned = False
            self._critical_battery_warned = False
