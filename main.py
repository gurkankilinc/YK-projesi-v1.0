"""
YKİ (Yer Kontrol İstasyonu) - Faz 6
Ana uygulama: telemetri paneli ve komut girişi birlikte çalışır.

Mimari:
  - Telemetri thread'i: saniyede bir paneli günceller (satır 1..N)
  - Ana thread: panelin ALTINDA komut satırında input() bekler
  - İkisi aynı ekranı paylaşır ama farklı satır bölgelerinde çalışır
"""

import threading
import sys

from models import Plane
from parser import CommandParser, ParseError
from controller import MissionController, TransitionError
from telemetry import TelemetryService
from ui_renderer import UIRenderer
from event_log import EventLog, EventLevel
from ui_theme import Theme, Symbol


# ============================================================
# KOMUT SATIRI ÇİZİMİ
# ============================================================

def print_prompt(prefix: str = "") -> None:
    """
    Komut satırı istemini yeniden çizer.
    prefix: önceden yazılmış metin (örn. hata mesajı)
    """
    prompt = f"{Theme.ACCENT}{Theme.BOLD}YKI>{Theme.RESET} "
    if prefix:
        print(f"\n{prefix}")
    print(prompt, end="", flush=True)


# ============================================================
# KOMUT YÜRÜTME
# ============================================================

def handle_command(
    raw: str,
    parser: CommandParser,
    controller: MissionController,
    lock: threading.Lock,
    event_log: EventLog
) -> bool:
    """
    Komutu ayrıştır ve yürüt.
    Dönüş: True = devam et, False = çıkış yap.
    """
    try:
        cmd = parser.parse(raw)
        with lock:
            result = controller.execute(cmd)

        if result.should_exit:
            event_log.add("Sistem kapatma isteği alındı.", EventLevel.INFO)
            return False

        # Başarı mesajını log'a yaz
        event_log.add(f"'{raw.upper()}' → {result.message}", EventLevel.SUCCESS)
        return True

    except ParseError as e:
        event_log.add(f"Sözdizimi hatası: {e}", EventLevel.ERROR)
        return True

    except TransitionError as e:
        event_log.add(f"Geçersiz geçiş: {e}", EventLevel.ERROR)
        return True

    except Exception as e:
        event_log.add(f"Beklenmedik hata: {e}", EventLevel.ERROR)
        return True


# ============================================================
# ANA DÖNGÜ
# ============================================================

def main() -> None:
    # ----- Paylaşılan kaynakları oluştur -----
    plane      = Plane()
    parser     = CommandParser()
    controller = MissionController(plane)
    lock       = threading.Lock()
    event_log  = EventLog(capacity=6)
    renderer   = UIRenderer(event_log)
    telemetry  = TelemetryService(plane, controller, lock, renderer, event_log)

    # ----- Açılış ekranı -----
    renderer.render_splash()

    # ----- Başlangıç log mesajı -----
    event_log.add("Sistem başlatıldı. Komut girmek için hazır.", EventLevel.INFO)

    # ----- Telemetri thread'ini başlat -----
    telemetry.start()

    # ----- Komut döngüsü -----
    # Telemetri thread'i üst satırlarda panel çiziyor.
    # Biz burada altta input() bekliyoruz — iki şey eş zamanlı çalışıyor.

    running = True
    while running:
        try:
            # İstemi çiz ve kullanıcıyı bekle
            print_prompt()
            raw = input()

            # Boş girdi — sadece prompt'u yenile
            if not raw.strip():
                continue

            # Komutu işle
            running = handle_command(raw, parser, controller, lock, event_log)

        except (KeyboardInterrupt, EOFError):
            # Ctrl+C veya Ctrl+D ile çıkış
            event_log.add("Kullanıcı çıkışı (Ctrl+C).", EventLevel.INFO)
            running = False

    # ----- Telemetriyi durdur ve kapanış ekranını göster -----
    telemetry.stop()
    renderer.render_shutdown(plane)


# ============================================================
# GİRİŞ NOKTASI
# ============================================================

if __name__ == "__main__":
    main()
