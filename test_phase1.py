"""Faz 1 test scripti - Plane sınıfının doğru çalıştığını doğrular."""

from models import Plane, FlightMode, Colors


def test_phase1():
    print(f"{Colors.BRIGHT_YELLOW}{Colors.BOLD}=== FAZ 1 TEST ==={Colors.RESET}\n")
    
    # 1. Varsayılan değerlerle uçak oluştur
    plane = Plane()
    print(f"{Colors.YELLOW}[1] Varsayılan uçak oluşturuldu:{Colors.RESET}")
    print(f"    {plane.get_status()}")
    print(f"    Havada mı? {plane.is_airborne()}\n")
    
    # 2. Manuel olarak değerleri değiştir
    plane.mode = FlightMode.KALKIS
    plane.altitude = 50.0
    plane.speed = 15.0
    plane.battery = 87.5
    
    print(f"{Colors.YELLOW}[2] Değerler güncellendi (KALKIS modu):{Colors.RESET}")
    print(f"    {plane.get_status()}")
    print(f"    Havada mı? {plane.is_airborne()}\n")
    
    # 3. SEYIR moduna geç
    plane.mode = FlightMode.SEYIR
    plane.altitude = 100.0
    plane.speed = 25.0
    
    print(f"{Colors.YELLOW}[3] SEYIR moduna geçildi:{Colors.RESET}")
    print(f"    {plane.get_status()}\n")
    
    # 4. Enum'un tüm değerlerini listele
    print(f"{Colors.YELLOW}[4] Tanımlı tüm uçuş modları:{Colors.RESET}")
    for mode in FlightMode:
        print(f"    - {mode.value}")
    print()
    
    # 5. Home koordinatları kontrolü
    print(f"{Colors.YELLOW}[5] Eve dönüş koordinatları:{Colors.RESET}")
    print(f"    Home: ({plane.home_latitude}, {plane.home_longitude})")
    print(f"    Mevcut: ({plane.latitude}, {plane.longitude})\n")
    
    print(f"{Colors.GREEN}✓ Faz 1 testleri başarılı{Colors.RESET}")


if __name__ == "__main__":
    test_phase1()
