"""
YKİ (Yer Kontrol İstasyonu) - Faz 6 (güncellenmiş UIRenderer)
Panel çizimi: ekranı silmek yerine imleci üste götürüp üzerine yazar.
Komut satırına dokunmaz — alt kısım kullanıcıya ayrılmış.
"""

import time

from models import Plane, FlightMode
from ui_theme import Theme, Symbol
from event_log import EventLog, EventLevel


PANEL_WIDTH = 68
INNER_WIDTH = PANEL_WIDTH - 2
BAR_WIDTH   = 44

# Panel + log alanının kaç satır kapladığı.
# Telemetri bu satırları çizip durur; komut satırı bunun ALTINDA kalır.
# Değişirse burası güncellenmeli.
PANEL_LINES = 22   # başlık(1) + sep(1) + header(1) + sep(1) + 4 veri(4)
                   # + sep(1) + pil(1) + bar(1) + alt(1) + boş(1)
                   # + "Olay Akışı" başlığı(2) + 6 olay satırı(6) + boş(1) = 22


class UIRenderer:
    def __init__(self, event_log: EventLog):
        self.event_log = event_log
        self.mission_start_time: float | None = None

    # ============================================================
    # AÇILIŞ / KAPANIŞ
    # ============================================================

    def render_splash(self) -> None:
        """Program başlangıcında ASCII sanat ekranı + geri sayım."""
        print("\033[2J\033[H", end="")          # sadece başlangıçta tamamen temizle

        ascii_art = [
            "",
            "          ██╗   ██╗██╗  ██╗██╗",
            "          ╚██╗ ██╔╝██║ ██╔╝██║",
            "           ╚████╔╝ █████╔╝ ██║",
            "            ╚██╔╝  ██╔═██╗ ██║",
            "             ██║   ██║  ██╗██║",
            "             ╚═╝   ╚═╝  ╚═╝╚═╝",
            "",
            "         YER KONTROL İSTASYONU",
            "                 v1.0",
            "",
        ]
        for line in ascii_art:
            if any(c in line for c in "█╗╔╚╝═║"):
                print(f"{Theme.ACCENT}{Theme.BOLD}{line}{Theme.RESET}")
            else:
                print(f"{Theme.SECONDARY}{line}{Theme.RESET}")

        ready = f"  {Symbol.DOT_FILLED} SISTEM HAZIR"
        print(f"\n{Theme.SUCCESS}{Theme.BOLD}{ready.center(PANEL_WIDTH)}{Theme.RESET}\n")

        for i in [3, 2, 1]:
            msg = f"Telemetri başlatılıyor... {i}"
            print(f"\r{Theme.GRAY}{msg.center(PANEL_WIDTH)}{Theme.RESET}", end="", flush=True)
            time.sleep(0.5)

        # Ekranı temizle — artık panel modu başlıyor
        print("\033[2J\033[H", end="")

    def render_shutdown(self, plane: Plane) -> None:
        """CIKIS komutunda gösterilen özet ekranı."""
        print("\033[2J\033[H", end="")
        print()
        print(f"{Theme.ACCENT}{Theme.BOLD}{'═' * PANEL_WIDTH}{Theme.RESET}")
        print(f"{Theme.ACCENT}{Theme.BOLD}{'SİSTEM KAPATILIYOR'.center(PANEL_WIDTH)}{Theme.RESET}")
        print(f"{Theme.ACCENT}{Theme.BOLD}{'═' * PANEL_WIDTH}{Theme.RESET}\n")
        lines = [
            f"  Son Mod    : {plane.mode.value}",
            f"  İrtifa     : {plane.altitude:.1f} m",
            f"  Konum      : {plane.latitude:.5f}°N, {plane.longitude:.5f}°E",
            f"  Pil Kalan  : %{plane.battery:.1f}",
        ]
        for line in lines:
            print(f"{Theme.PRIMARY}{line}{Theme.RESET}")
        print(f"\n{Theme.SUCCESS}  {Symbol.SUCCESS} Bağlantı sonlandırıldı.{Theme.RESET}\n")

    # ============================================================
    # ANA PANEL  (imleci üste götür, üzerine yaz)
    # ============================================================

    def render_panel(self, snapshot: dict) -> None:
        """
        Ekranı SİLMEDEN imleci (1,1)'e götürüp paneli üzerine yazar.
        Komut satırı panelin altında, dokunulmaz.
        """
        if (snapshot["mode"] != FlightMode.YERDE
                and self.mission_start_time is None):
            self.mission_start_time = time.time()

        # İmleci sol üste götür (temizleme yok)
        print("\033[H", end="")

        self._draw_top_border()
        self._draw_header()
        self._draw_separator()
        self._draw_mode_row(snapshot["mode"])
        self._draw_altitude_row(snapshot)
        self._draw_speed_row(snapshot["speed"])
        self._draw_position_row(snapshot["latitude"], snapshot["longitude"])
        self._draw_separator()
        self._draw_battery_row(snapshot["battery"])
        self._draw_battery_bar(snapshot["battery"])
        self._draw_bottom_border()

        # Akan olay günlüğü
        self._draw_event_log()

    # ============================================================
    # ÇERÇEVE
    # ============================================================

    def _draw_top_border(self) -> None:
        self._println(f"{Theme.SECONDARY}"
                      f"{Symbol.BOX_TL}{Symbol.BOX_H*(PANEL_WIDTH-2)}{Symbol.BOX_TR}"
                      f"{Theme.RESET}")

    def _draw_bottom_border(self) -> None:
        self._println(f"{Theme.SECONDARY}"
                      f"{Symbol.BOX_BL}{Symbol.BOX_H*(PANEL_WIDTH-2)}{Symbol.BOX_BR}"
                      f"{Theme.RESET}")

    def _draw_separator(self) -> None:
        self._println(
            f"{Theme.SECONDARY}{Symbol.BOX_V}"
            f"{Theme.DARK_GRAY}{Symbol.THIN_H * (PANEL_WIDTH-2)}"
            f"{Theme.SECONDARY}{Symbol.BOX_V}{Theme.RESET}"
        )

    # ============================================================
    # BAŞLIK
    # ============================================================

    def _draw_header(self) -> None:
        title    = f" {Symbol.DOT_FILLED} YKI v1.0"
        clock    = time.strftime("%H:%M:%S")
        mission  = self._format_mission_time()
        right    = f"{clock}  {Symbol.RIGHT_ARROW}  T+{mission} "

        padding  = INNER_WIDTH - len(title) - len(right)
        padding  = max(1, padding)

        c_title  = f"{Theme.ACCENT}{Theme.BOLD}{title}{Theme.RESET}"
        c_right  = f"{Theme.PRIMARY}{right}{Theme.RESET}"

        self._println(
            f"{Theme.SECONDARY}{Symbol.BOX_V}{Theme.RESET}"
            f"{c_title}{' '*padding}{c_right}"
            f"{Theme.SECONDARY}{Symbol.BOX_V}{Theme.RESET}"
        )

    def _format_mission_time(self) -> str:
        if self.mission_start_time is None:
            return "00:00"
        elapsed = int(time.time() - self.mission_start_time)
        return f"{elapsed//60:02d}:{elapsed%60:02d}"

    # ============================================================
    # VERİ SATIRLARI
    # ============================================================

    def _draw_mode_row(self, mode: FlightMode) -> None:
        symbol, color = self._mode_visuals(mode)
        label = " Mod        :"
        value = f" {symbol}  {mode.value}"
        self._draw_row(label, value, color, bold=True)

    def _draw_altitude_row(self, s: dict) -> None:
        label = " İrtifa     :"
        value = f" {s['altitude']:7.1f} m"
        if s["mode"] == FlightMode.KALKIS:
            value += f"  →  hedef: {s['target_altitude']:.0f} m"
        self._draw_row(label, value, Theme.PRIMARY)

    def _draw_speed_row(self, speed: float) -> None:
        self._draw_row(" Hız        :", f" {speed:7.1f} m/s", Theme.PRIMARY)

    def _draw_position_row(self, lat: float, lon: float) -> None:
        self._draw_row(
            " Konum      :",
            f" {lat:.5f}°N, {lon:.5f}°E",
            Theme.PRIMARY
        )

    def _draw_battery_row(self, battery: float) -> None:
        color   = self._battery_color(battery)
        warning = ""
        if battery < 20:
            warning = f"  {Symbol.WARNING} KRİTİK"
        elif battery < 50:
            warning = f"  {Symbol.WARNING} DÜŞÜK"
        self._draw_row(" Pil        :", f" %{battery:5.1f}{warning}",
                       color, bold=True)

    def _draw_battery_bar(self, battery: float) -> None:
        filled = int((battery / 100.0) * BAR_WIDTH)
        empty  = BAR_WIDTH - filled
        color  = self._battery_color(battery)

        bar = (f"{color}{Symbol.BAR_FULL * filled}"
               f"{Theme.DARK_GRAY}{Symbol.BAR_EMPTY * empty}{Theme.RESET}")

        label  = "  ["
        suffix = "]"
        pad    = INNER_WIDTH - len(label) - BAR_WIDTH - len(suffix)

        self._println(
            f"{Theme.SECONDARY}{Symbol.BOX_V}{Theme.RESET}"
            f"{Theme.DARK_GRAY}{label}{Theme.RESET}"
            f"{bar}"
            f"{Theme.DARK_GRAY}{suffix}{Theme.RESET}"
            f"{' ' * pad}"
            f"{Theme.SECONDARY}{Symbol.BOX_V}{Theme.RESET}"
        )

    # ============================================================
    # AKAN OLAY GÜNLÜĞÜ
    # ============================================================

    def _draw_event_log(self) -> None:
        events = self.event_log.get_all()

        # Boş satır + başlık
        self._println("")
        self._println(f"{Theme.DARK_GRAY}  ─── Olay Akışı ───{Theme.RESET}")

        for event in events:
            symbol, color = self._event_visuals(event.level)
            msg = event.message
            max_len = PANEL_WIDTH - 18
            if len(msg) > max_len:
                msg = msg[:max_len - 3] + "..."
            self._println(
                f"  {Theme.DARK_GRAY}{event.time_str()}{Theme.RESET}"
                f"  {color}{symbol}{Theme.RESET}"
                f"  {color}{msg}{Theme.RESET}"
            )

        # Kalan boş satırları doldur (eski içeriği ezmek için)
        # EventLog capacity=6, her zaman 6 satır çiziyoruz
        for _ in range(6 - len(events)):
            self._println(f"{' ' * PANEL_WIDTH}")

        # Komut satırı ayracı
        self._println("")

    # ============================================================
    # YARDIMCILAR
    # ============================================================

    def _draw_row(self, label: str, value: str,
                  color: str = "", bold: bool = False) -> None:
        """Etiket + değer satırı çiz (padding otomatik)."""
        pad = max(1, INNER_WIDTH - len(label) - len(value))
        bold_code = Theme.BOLD if bold else ""
        self._println(
            f"{Theme.SECONDARY}{Symbol.BOX_V}{Theme.RESET}"
            f"{Theme.SECONDARY}{label}{Theme.RESET}"
            f"{color}{bold_code}{value}{Theme.RESET}"
            f"{' ' * pad}"
            f"{Theme.SECONDARY}{Symbol.BOX_V}{Theme.RESET}"
        )

    def _println(self, text: str) -> None:
        """
        Satırı yazar ve satır sonuna kadar boşlukla doldurur.
        '\033[K' (erase to end of line) — eski karakterlerin kalıntısını temizler.
        Bu, ekranı silmeden üzerine yazmanın anahtarıdır.
        """
        print(f"{text}\033[K")

    def _mode_visuals(self, mode: FlightMode) -> tuple[str, str]:
        mapping = {
            FlightMode.YERDE:   (Symbol.DOT_EMPTY,  Theme.GRAY),
            FlightMode.KALKIS:  (Symbol.UP_ARROW,   Theme.PRIMARY),
            FlightMode.SEYIR:   (Symbol.RIGHT_ARROW,Theme.ACCENT),
            FlightMode.GOREV:   (Symbol.DOT_FILLED, Theme.ACCENT),
            FlightMode.EVE_DON: (Symbol.HOME_ARROW, Theme.WARNING),
            FlightMode.INIS:    (Symbol.DOWN_ARROW,  Theme.PRIMARY),
            FlightMode.ACIL:    (Symbol.WARNING,    Theme.DANGER),
        }
        return mapping.get(mode, (Symbol.DOT_EMPTY, Theme.GRAY))

    def _battery_color(self, battery: float) -> str:
        if battery < 20:
            return Theme.DANGER
        if battery < 50:
            return Theme.WARNING
        return Theme.SUCCESS

    def _event_visuals(self, level: EventLevel) -> tuple[str, str]:
        mapping = {
            EventLevel.INFO:    (Symbol.INFO,    Theme.GRAY),
            EventLevel.SUCCESS: (Symbol.SUCCESS, Theme.SUCCESS),
            EventLevel.WARNING: (Symbol.WARNING, Theme.WARNING),
            EventLevel.ERROR:   (Symbol.ERROR,   Theme.DANGER),
            EventLevel.AUTO:    (Symbol.EVENT,   Theme.ACCENT),
        }
        return mapping.get(level, (Symbol.INFO, Theme.GRAY))
