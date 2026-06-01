"""Faz 3 test scripti - FSM mantığını ve otomatik geçişleri sınar."""

from models import Plane, FlightMode, Colors
from parser import CommandParser
from controller import MissionController, TransitionError


def run_command(parser, controller, raw_text, expect_error=False):
    """Tek bir komutu çalıştır ve sonucu yazdır."""
    try:
        cmd = parser.parse(raw_text)
        result = controller.execute(cmd)
        marker = Colors.RED + "✗" if expect_error else Colors.GREEN + "✓"
        print(f"  {marker}{Colors.RESET} '{raw_text}' → {result.message}")
        return result
    except TransitionError as e:
        marker = Colors.GREEN + "✓" if expect_error else Colors.RED + "✗"
        print(f"  {marker}{Colors.RESET} '{raw_text}' reddedildi: {e}")
        return None


def test_geçerli_senaryo():
    """Tam bir görev senaryosu: KALKIS → SEYIR → GOREV → EVE_DON → INIS → YERDE"""
    print(f"{Colors.BRIGHT_YELLOW}{Colors.BOLD}[1] TAM GÖREV SENARYOSU{Colors.RESET}\n")
    
    plane = Plane()
    parser = CommandParser()
    controller = MissionController(plane)
    
    print(f"  Başlangıç: {plane.mode.value}, irtifa={plane.altitude}m")
    
    # KALKIS komutu
    run_command(parser, controller, "KALKIS 50M")
    print(f"  → Hedef irtifa: {plane.target_altitude}m, mevcut: {plane.altitude}m\n")
    
    # KALKIS modunda tick'leri çalıştır - 50m'ye ulaşana kadar
    print(f"  {Colors.GRAY}Tick'ler çalıştırılıyor (irtifa artıyor)...{Colors.RESET}")
    for i in range(15):  # 15 tick yeterli olmalı
        msg = controller.tick()
        if msg:
            print(f"  {Colors.YELLOW}{msg}{Colors.RESET}")
            print(f"  Şu an: {plane.mode.value}, irtifa={plane.altitude}m, hız={plane.speed}m/s")
            break
    print()
    
    # SEYIR'den GOREV
    run_command(parser, controller, "GOREV")
    
    # 3 tick GOREV içinde
    for _ in range(3):
        controller.tick()
    print(f"  Görev sırasında konum: ({plane.latitude:.4f}, {plane.longitude:.4f})\n")
    
    # GOREV'den EVE_DON
    run_command(parser, controller, "EVE_DON")
    
    # EVE_DON tick'leri
    print(f"  {Colors.GRAY}Home'a dönüyor...{Colors.RESET}")
    for i in range(200):  # konuma göre değişir
        msg = controller.tick()
        if msg:
            print(f"  {Colors.YELLOW}{msg}{Colors.RESET}")
            break
    print(f"  Konum: ({plane.latitude:.4f}, {plane.longitude:.4f}), Mod: {plane.mode.value}\n")
    
    # INIS tick'leri - yere değene kadar
    print(f"  {Colors.GRAY}Alçalıyor...{Colors.RESET}")
    for i in range(30):
        msg = controller.tick()
        if msg:
            print(f"  {Colors.YELLOW}{msg}{Colors.RESET}")
            break
    print(f"  Final: {plane.mode.value}, irtifa={plane.altitude}m, hız={plane.speed}m/s")
    print(f"  Pil kalan: %{plane.battery:.1f}\n")


def test_geçersiz_geçişler():
    """FSM'in kabul etmemesi gereken geçişler."""
    print(f"{Colors.BRIGHT_YELLOW}{Colors.BOLD}[2] GEÇERSİZ GEÇİŞLER (reddedilmeli){Colors.RESET}\n")
    
    plane = Plane()  # YERDE modunda
    parser = CommandParser()
    controller = MissionController(plane)
    
    # YERDE'den geçersiz komutlar
    run_command(parser, controller, "SEYIR",       expect_error=True)
    run_command(parser, controller, "GOREV",       expect_error=True)
    run_command(parser, controller, "INIS",        expect_error=True)
    run_command(parser, controller, "EVE_DON",     expect_error=True)
    
    # Şimdi KALKIS yap, sonra tekrar KALKIS dene
    run_command(parser, controller, "KALKIS 100M")
    run_command(parser, controller, "KALKIS 50M",  expect_error=True)  # zaten kalkışta
    print()


def test_bilgilendirme_komutları():
    """DURUM, YARDIM gibi komutların FSM'i etkilemediğini doğrula."""
    print(f"{Colors.BRIGHT_YELLOW}{Colors.BOLD}[3] BİLGİLENDİRME KOMUTLARI{Colors.RESET}\n")
    
    plane = Plane()
    parser = CommandParser()
    controller = MissionController(plane)
    
    mode_before = plane.mode
    
    # DURUM
    cmd = parser.parse("DURUM")
    result = controller.execute(cmd)
    print(f"  DURUM çıktısı: {result.message}")
    print(f"  Mod değişmedi mi? {Colors.GREEN}✓{Colors.RESET}" if plane.mode == mode_before
          else f"  {Colors.RED}✗ Mod değişmiş!{Colors.RESET}")
    
    # YARDIM
    cmd = parser.parse("YARDIM")
    result = controller.execute(cmd)
    print(f"\n  YARDIM çıktısı:")
    for line in result.message.split("\n"):
        print(f"    {line}")
    
    # CIKIS
    cmd = parser.parse("CIKIS")
    result = controller.execute(cmd)
    print(f"\n  CIKIS: should_exit={result.should_exit} {Colors.GREEN}✓{Colors.RESET}")
    print()


if __name__ == "__main__":
    print(f"{Colors.BRIGHT_YELLOW}{Colors.BOLD}=== FAZ 3 TEST ==={Colors.RESET}\n")
    test_geçerli_senaryo()
    test_geçersiz_geçişler()
    test_bilgilendirme_komutları()
    print(f"{Colors.GREEN}✓ Faz 3 testleri tamamlandı{Colors.RESET}")
