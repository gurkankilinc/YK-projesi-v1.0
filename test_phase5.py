"""
Faz 5 test scripti - Yeni UI'ı tam senaryoyla sınar.

Test akışı:
1. Açılış ekranı görünür
2. Telemetri paneli başlar (siyah-sarı tema)
3. Otomatik bir senaryo oynatılır: KALKIS -> SEYIR -> GOREV -> EVE_DON -> INIS -> YERDE
4. Akan olay günlüğü tüm geçişleri ve komut olaylarını gösterir
5. Kapanış ekranı görünür
"""

import threading
import time

from models import Plane
from parser import CommandParser
from controller import MissionController
from telemetry import TelemetryService
from ui_renderer import UIRenderer
from event_log import EventLog, EventLevel


def send_command(parser, controller, lock, event_log, raw_text):
    """Komutu çalıştır ve olay log'una kaydet."""
    try:
        cmd = parser.parse(raw_text)
        with lock:
            result = controller.execute(cmd)
        # Kullanıcı komutunu olay log'una yaz
        event_log.add(f"Komut: '{raw_text}' - {result.message}", EventLevel.SUCCESS)
        return result
    except Exception as e:
        event_log.add(f"HATA: '{raw_text}' - {e}", EventLevel.ERROR)
        return None


def main():
    # Paylaşılan kaynaklar
    plane = Plane()
    parser = CommandParser()
    controller = MissionController(plane)
    lock = threading.Lock()
    event_log = EventLog(capacity=6)
    renderer = UIRenderer(event_log)
    telemetry = TelemetryService(plane, controller, lock, renderer, event_log)
    
    # 1. Açılış ekranı
    renderer.render_splash()
    
    # 2. Telemetri başlat
    telemetry.start()
    time.sleep(2)  # boş paneli görmek için
    
    # 3. Senaryo: KALKIS 25M (kısa - test için)
    send_command(parser, controller, lock, event_log, "KALKIS 25M")
    time.sleep(7)   # ~5 tick'te 25m'ye ulaşır
    
    # SEYIR -> GOREV
    send_command(parser, controller, lock, event_log, "GOREV")
    time.sleep(3)
    
    # GOREV -> EVE_DON
    send_command(parser, controller, lock, event_log, "EVE_DON")
    time.sleep(15)  # home'a dönüş + iniş için
    
    # 4. Telemetri durdur, kapanış ekranı
    telemetry.stop()
    renderer.render_shutdown(plane)


if __name__ == "__main__":
    main()
