"""Faz 2 test scripti - CommandParser'ı hem geçerli hem geçersiz girdilerle sınar."""

from parser import CommandParser, ParseError, CommandType
from models import Colors


def test_valid_commands(parser: CommandParser):
    """Geçerli komutların doğru parse edildiğini doğrula."""
    print(f"{Colors.BRIGHT_YELLOW}{Colors.BOLD}[1] GEÇERLİ KOMUTLAR{Colors.RESET}\n")
    
    test_cases = [
        # (girdi, beklenen tip, beklenen parametre)
        ("KALKIS 100M",     CommandType.KALKIS,      100.0),
        ("kalkis 50m",      CommandType.KALKIS,      50.0),      # küçük harf
        ("KALKIŞ 75",       CommandType.KALKIS,      75.0),      # Türkçe + M'siz
        ("  KALKIS  200M ", CommandType.KALKIS,      200.0),     # fazla boşluk
        ("SEYIR",           CommandType.SEYIR,       None),
        ("SEYİR",           CommandType.SEYIR,       None),
        ("INIS BASLAT",     CommandType.INIS_BASLAT, None),      # NOT: 'INIS' tek başına da çalışır
        ("INIS",            CommandType.INIS_BASLAT, None),
        ("EVE_DON",         CommandType.EVE_DON,     None),
        ("RTL",             CommandType.EVE_DON,     None),       # alias
        ("GOREV",           CommandType.GOREV,       None),
        ("DURUM",           CommandType.DURUM,       None),
        ("status",          CommandType.DURUM,       None),       # alias
        ("YARDIM",          CommandType.YARDIM,      None),
        ("?",               CommandType.YARDIM,      None),
        ("CIKIS",           CommandType.CIKIS,       None),
        ("exit",            CommandType.CIKIS,       None),
    ]
    
    for raw, expected_type, expected_param in test_cases:
        try:
            cmd = parser.parse(raw)
            if cmd.type == expected_type and cmd.parameter == expected_param:
                print(f"  {Colors.GREEN}✓{Colors.RESET} '{raw}' -> {cmd}")
            else:
                print(f"  {Colors.RED}✗{Colors.RESET} '{raw}' -> {cmd} "
                      f"(beklenen: {expected_type.value}, {expected_param})")
        except ParseError as e:
            print(f"  {Colors.RED}✗{Colors.RESET} '{raw}' beklenmedik hata: {e}")
    print()


def test_invalid_commands(parser: CommandParser):
    """Geçersiz komutların doğru şekilde reddedildiğini doğrula."""
    print(f"{Colors.BRIGHT_YELLOW}{Colors.BOLD}[2] GEÇERSİZ KOMUTLAR (hata bekleniyor){Colors.RESET}\n")
    
    invalid_inputs = [
        "",                  # boş string
        "   ",               # sadece boşluk
        "UCUR",              # bilinmeyen komut
        "KALKIS",            # parametre eksik
        "KALKIS ABC",        # parametre sayısal değil
        "KALKIS 0",          # parametre sıfır (KALKIS için geçersiz)
        "KALKIS -50",        # negatif irtifa
    ]
    
    for raw in invalid_inputs:
        try:
            cmd = parser.parse(raw)
            print(f"  {Colors.RED}✗{Colors.RESET} '{raw}' -> {cmd} (HATA BEKLENİYORDU!)")
        except ParseError as e:
            print(f"  {Colors.GREEN}✓{Colors.RESET} '{raw}' reddedildi: {e}")
    print()


def test_interactive(parser: CommandParser):
    """İsteğe bağlı: kullanıcı kendi girdilerini denesin."""
    print(f"{Colors.BRIGHT_YELLOW}{Colors.BOLD}[3] İNTERAKTİF MOD (çıkmak için CIKIS yaz){Colors.RESET}\n")
    
    while True:
        try:
            raw = input(f"{Colors.YELLOW}YKI> {Colors.RESET}")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        
        try:
            cmd = parser.parse(raw)
            print(f"  {Colors.GREEN}→ Parse edildi: {cmd}{Colors.RESET}")
            if cmd.type == CommandType.CIKIS:
                break
        except ParseError as e:
            print(f"  {Colors.RED}→ Hata: {e}{Colors.RESET}")


if __name__ == "__main__":
    print(f"{Colors.BRIGHT_YELLOW}{Colors.BOLD}=== FAZ 2 TEST ==={Colors.RESET}\n")
    
    parser = CommandParser()
    test_valid_commands(parser)
    test_invalid_commands(parser)
    
    # İnteraktif modu açmak istersen aşağıdaki satırın başındaki # işaretini kaldır:
    # test_interactive(parser)
    
    print(f"{Colors.GREEN}✓ Faz 2 testleri tamamlandı{Colors.RESET}")
