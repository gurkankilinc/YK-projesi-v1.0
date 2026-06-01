"""
Faz 4 test scripti - TelemetryService'i sınar.

Bu test interaktif değil: bir senaryoyu otomatik oynatır,
arka planda telemetri panelini güncellerken zamanla komutlar gönderir.
"""

import threading
import time

from models import Plane, Colors
from parser import CommandParser
from controller import MissionController
from telemetry import TelemetryService


def send_command(parser, controller, lock, raw_text):
    """Komutu lock altında uygula (telemetri thread'iyle çakışmasın)."""
    cmd = parser.parse(raw_text)
    with lock:
        result = controller.execute(cmd)
    return result


def main():
    # Paylaşılan kaynaklar
    plane = Plane()
    parser = CommandParser()
    controller = MissionController(plane)
    lock = threading.Lock()
    
    telemetry = TelemetryService(plane, controller, lock)
    
    # Telemetri thread'i başlat
    telemetry.start()
    
    # Başlangıçta paneli görmek için biraz bekle
    time.sleep(2)
    
    # Senaryo: KALKIS 30M (kısa, hızlı görsün)
    send_command(parser, controller, lock, "KALKIS 30M")
    
    # KALKIS otomatik tamamlanana kadar bekle (~7 saniye: 30m / 5 m/s)
    time.sleep(8)
    
    # SEYIR -> GOREV
    send_command(parser, controller, lock, "GOREV")
    time.sleep(3)
    
    # GOREV -> EVE_DON
    send_command(parser, controller, lock, "EVE_DON")
    
    # Home'a dön + iniş + yer (yaklaşık 15-20 saniye sürer)
    time.sleep(25)
    
    # Telemetri'yi durdur
    telemetry.stop()
    
    # Final
    print(f"\n{Colors.GREEN}✓ Faz 4 senaryosu tamamlandı{Colors.RESET}")
    print(f"  Son mod  : {plane.mode.value}")
    print(f"  İrtifa   : {plane.altitude:.1f}m")
    print(f"  Pil      : %{plane.battery:.1f}")


if __name__ == "__main__":
    main()
