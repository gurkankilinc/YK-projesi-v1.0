"""
YKİ (Yer Kontrol İstasyonu) - Faz 5
Olay günlüğü: Komutları, otomatik geçişleri ve hataları zaman damgalı tutar.
"""

import time
from collections import deque
from dataclasses import dataclass
from enum import Enum


class EventLevel(Enum):
    """Olay seviyesi - renklendirme ve ikon seçimi için."""
    INFO = "INFO"           # bilgi (komut alındı)
    SUCCESS = "SUCCESS"     # başarı (mod değişti)
    WARNING = "WARNING"     # uyarı (düşük pil)
    ERROR = "ERROR"         # hata (geçersiz komut)
    AUTO = "AUTO"           # otomatik geçiş


@dataclass
class Event:
    """Tek bir olayı temsil eder."""
    timestamp: float        # epoch saniye
    level: EventLevel
    message: str
    
    def time_str(self) -> str:
        """Olay zamanını HH:MM:SS biçiminde döndür."""
        return time.strftime("%H:%M:%S", time.localtime(self.timestamp))


class EventLog:
    """
    Olayları FIFO mantığıyla tutan halka tampon (ring buffer).
    Akan log için: panelin altında son N olay sürekli kayar.
    
    deque(maxlen=N) kullanıyoruz - kapasiteye ulaşınca eski olaylar
    otomatik silinir, ekstra yönetim gerekmez.
    """
    
    def __init__(self, capacity: int = 6):
        self.events: deque[Event] = deque(maxlen=capacity)
    
    def add(self, message: str, level: EventLevel = EventLevel.INFO) -> None:
        """Yeni bir olay ekle. Kapasite aşılırsa en eski silinir."""
        event = Event(
            timestamp=time.time(),
            level=level,
            message=message
        )
        self.events.append(event)
    
    def get_all(self) -> list[Event]:
        """Tüm olayları liste olarak döndür (eskiden yeniye)."""
        return list(self.events)
    
    def clear(self) -> None:
        """Tüm olayları temizle."""
        self.events.clear()
