"""
Faz 6 entegrasyon testi.
main.py'nin input() kısmını otomatik simüle eder.
Gerçek kullanımda 'python main.py' çalıştırılır.
"""

import threading
import time

from models import Plane
from parser import CommandParser
from controller import MissionController
from telemetry import TelemetryService
from ui_renderer import UIRenderer
from event_log import EventLog, EventLevel
from main import handle_command


def main():
    plane      = Plane()
    parser     = CommandParser()
    controller = MissionController(plane)
    lock       = threading.Lock()
    event_log  = EventLog(capacity=6)
    renderer   = UIRenderer(event_log)
    telemetry  = TelemetryService(plane, controller, lock, renderer, event_log)

    event_log.add("Entegrasyon testi başladı.", EventLevel.INFO)
    telemetry.start()

    # Senaryo: komutlar + beklenen hata denemeleri
    scenario = [
        (2,  "SEYIR"),         # geçersiz (YERDE'den SEYIR olmaz) → ERROR log
        (3,  "KALKIS 40M"),    # geçerli
        (9,  "KALKIS 20M"),    # geçersiz (zaten KALKIS modunda) → ERROR log
        (12, "GOREV"),         # geçerli (SEYIR'e ulaşınca)
        (15, "EVE_DON"),       # geçerli
        (28, "CIKIS"),         # çıkış
    ]

    start = time.time()
    for delay, cmd in scenario:
        time.sleep(max(0, delay - (time.time() - start)))
        running = handle_command(cmd, parser, controller, lock, event_log)
        if not running:
            break

    telemetry.stop()
    renderer.render_shutdown(plane)
    print(f"\nTest tamamlandı. Son mod: {plane.mode.value}, Pil: %{plane.battery:.1f}")


if __name__ == "__main__":
    main()
