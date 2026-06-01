"""
YKİ (Yer Kontrol İstasyonu) - Faz 1
Temel veri modelleri: FlightMode enum'u ve Plane sınıfı
"""

from dataclasses import dataclass, field
from enum import Enum


class FlightMode(Enum):
    """Uçağın bulunabileceği uçuş modları."""
    YERDE = "YERDE"
    KALKIS = "KALKIS"
    SEYIR = "SEYIR"
    GOREV = "GOREV"
    EVE_DON = "EVE_DON"
    INIS = "INIS"
    ACIL = "ACIL"


class Colors:
    """ANSI renk kodları - siyah-sarı tema için hazırlık.
    Faz 5'te aktif olarak kullanılacak."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    
    # Sarı tonları
    YELLOW = "\033[33m"
    BRIGHT_YELLOW = "\033[93m"
    
    # Siyah ve gri tonları
    BLACK = "\033[30m"
    GRAY = "\033[90m"
    
    # Arka plan
    BG_BLACK = "\033[40m"
    BG_YELLOW = "\033[43m"
    
    # Uyarı/bilgi için ek renkler (sadece gerektiğinde)
    RED = "\033[31m"
    GREEN = "\033[32m"


@dataclass
class Plane:
    """
    Sanal İHA modeli. Sadece anlık durum verilerini tutar.
    FSM mantığı veya komut işleme bu sınıfın sorumluluğunda DEĞİLDİR.
    """
    # Konum bilgileri (varsayılan: İstanbul merkezi)
    latitude: float = 41.0082
    longitude: float = 28.9784
    altitude: float = 0.0          # metre
    
    # Hareket bilgileri
    speed: float = 0.0              # m/s
    heading: float = 0.0            # derece (0 = kuzey)
    
    # Sistem durumu
    battery: float = 100.0          # yüzde (0-100)
    mode: FlightMode = FlightMode.YERDE
    
    # Hedef değerler (komutlar tarafından set edilecek)
    target_altitude: float = 0.0    # KALKIS komutu için
    
    # Eve dönüş için başlangıç (home) koordinatları
    home_latitude: float = field(default=41.0082)
    home_longitude: float = field(default=28.9784)
    
    def get_status(self) -> str:
        """Uçağın anlık durumunu okunabilir bir string olarak döndürür."""
        return (
            f"Mod: {self.mode.value:<10} | "
            f"İrtifa: {self.altitude:6.1f}m | "
            f"Hız: {self.speed:5.1f}m/s | "
            f"Konum: ({self.latitude:.4f}, {self.longitude:.4f}) | "
            f"Pil: %{self.battery:5.1f}"
        )
    
    def is_airborne(self) -> bool:
        """Uçak havada mı? (YERDE değilse havadadır kabul edelim)"""
        return self.mode != FlightMode.YERDE
