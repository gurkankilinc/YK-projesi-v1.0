"""
YKİ (Yer Kontrol İstasyonu) - Faz 3
Görev Durum Kontrolcüsü: FSM (Finite State Machine) mantığıyla
uçağın hangi durumdan hangi duruma geçebileceğini kontrol eder.
"""

from dataclasses import dataclass
from typing import Optional

from models import Plane, FlightMode
from parser import Command, CommandType


# ============================================================
# DURUM GEÇİŞ TABLOSU (State Transition Table)
# ============================================================
# Anahtar: (mevcut_mod, komut_tipi)
# Değer:   geçilecek yeni_mod
#
# Bu tabloda OLMAYAN her kombinasyon geçersiz sayılır.
# Dijital elektronikteki state diagram'ın yazılım karşılığıdır.
# ============================================================

TRANSITION_TABLE: dict[tuple[FlightMode, CommandType], FlightMode] = {
    # YERDE'den sadece KALKIS yapılabilir
    (FlightMode.YERDE, CommandType.KALKIS):       FlightMode.KALKIS,
    
    # SEYIR'den GOREV, EVE_DON veya direkt İNİŞ
    (FlightMode.SEYIR, CommandType.GOREV):        FlightMode.GOREV,
    (FlightMode.SEYIR, CommandType.EVE_DON):      FlightMode.EVE_DON,
    (FlightMode.SEYIR, CommandType.INIS_BASLAT):  FlightMode.INIS,
    
    # GOREV'den SEYIR'e veya EVE_DON'a dönülebilir
    (FlightMode.GOREV, CommandType.SEYIR):        FlightMode.SEYIR,
    (FlightMode.GOREV, CommandType.EVE_DON):      FlightMode.EVE_DON,
    
    # EVE_DON sırasında manuel iniş tetiklenebilir
    (FlightMode.EVE_DON, CommandType.INIS_BASLAT): FlightMode.INIS,
}


# ============================================================
# FİZİKSEL SABİTLER
# ============================================================
# Otomatik geçişlerin (tick) ne zaman tetikleneceğini belirler.

CLIMB_RATE_MPS = 5.0           # Tırmanış hızı: m/s
DESCENT_RATE_MPS = 3.0         # Alçalma hızı: m/s
CRUISE_SPEED_MPS = 25.0        # Seyir hızı: m/s
BATTERY_DRAIN_PER_TICK = 0.1   # Her tick'te tükenen pil yüzdesi
ALTITUDE_TOLERANCE = 1.0       # İrtifa eşleşme toleransı: m
GROUND_ALTITUDE = 0.0          # Yer seviyesi: m


# ============================================================
# EXCEPTION
# ============================================================

class TransitionError(Exception):
    """Geçersiz durum geçişi denendiğinde fırlatılır."""
    pass


# ============================================================
# YÜRÜTME SONUCU (Execution Result)
# ============================================================

@dataclass
class ExecutionResult:
    """
    Bir komutun yürütülmesi sonrası dönen yapı.
    success: işlem başarılı mı?
    message: kullanıcıya gösterilecek bilgi mesajı
    should_exit: program sonlanmalı mı? (CIKIS komutu için)
    """
    success: bool
    message: str
    should_exit: bool = False


# ============================================================
# GÖREV KONTROLCÜSÜ (Mission Controller / FSM)
# ============================================================

class MissionController:
    """
    Uçağın görev durumunu yöneten FSM.
    
    İki tip durum geçişi vardır:
    1) Komut tetiklemeli geçiş: execute() içinde TRANSITION_TABLE ile
    2) Otomatik geçiş (fiziksel): tick() içinde irtifa/konum kontrolüyle
    """
    
    def __init__(self, plane: Plane):
        self.plane = plane
    
    # ---------- KOMUT YÜRÜTME ----------
    
    def execute(self, command: Command) -> ExecutionResult:
        """
        Komutu yürütür. FSM kurallarına uymuyorsa TransitionError fırlatır.
        Bilgilendirme komutlarını (DURUM, YARDIM, CIKIS) ayrıca işler.
        """
        # 1) Bilgilendirme komutları - FSM'i etkilemez
        if command.type == CommandType.DURUM:
            return ExecutionResult(True, self.plane.get_status())
        
        if command.type == CommandType.YARDIM:
            return ExecutionResult(True, self._help_text())
        
        if command.type == CommandType.CIKIS:
            return ExecutionResult(True, "Sistem kapatılıyor...", should_exit=True)
        
        # 2) FSM tetikleyici komutlar
        key = (self.plane.mode, command.type)
        
        if key not in TRANSITION_TABLE:
            raise TransitionError(
                f"Geçersiz geçiş: '{self.plane.mode.value}' modundayken "
                f"'{command.type.value}' komutu kabul edilmez."
            )
        
        new_mode = TRANSITION_TABLE[key]
        old_mode = self.plane.mode
        
        # 3) Geçişi uygula ve yan etkileri tetikle
        self.plane.mode = new_mode
        self._apply_transition_effects(command, old_mode, new_mode)
        
        return ExecutionResult(
            True,
            f"Mod değişti: {old_mode.value} → {new_mode.value}"
        )
    
    def _apply_transition_effects(
        self,
        command: Command,
        old_mode: FlightMode,
        new_mode: FlightMode
    ) -> None:
        """Mod geçişine eşlik eden Plane değişikliklerini uygular."""
        
        # KALKIS: hedef irtifa parametresini sakla
        if new_mode == FlightMode.KALKIS:
            self.plane.target_altitude = command.parameter
        
        # SEYIR: seyir hızına geç
        if new_mode == FlightMode.SEYIR:
            self.plane.speed = CRUISE_SPEED_MPS
        
        # GOREV: hız aynı kalır (seyirde olduğu varsayılır)
        # EVE_DON: heading home'a doğru ayarlanmalı (basit versiyon: sadece mod değişikliği)
        # INIS: hız kademeli olarak azalacak (tick içinde)
    
    # ---------- OTOMATİK GEÇİŞLER (TICK) ----------
    
    def tick(self) -> Optional[str]:
        """
        Her saniye telemetri thread'i tarafından çağrılır.
        Uçağın fiziksel durumunu günceller ve gerekiyorsa otomatik
        mod geçişlerini tetikler.
        
        Dönüş: otomatik bir geçiş olduysa açıklama mesajı, yoksa None.
        """
        transition_msg = None
        
        # Pil tüketimi (her aktif modda)
        if self.plane.mode != FlightMode.YERDE:
            self.plane.battery = max(0.0, self.plane.battery - BATTERY_DRAIN_PER_TICK)
        
        # Moda göre fiziksel güncelleme
        if self.plane.mode == FlightMode.KALKIS:
            transition_msg = self._tick_kalkis()
        elif self.plane.mode == FlightMode.SEYIR:
            self._tick_seyir()
        elif self.plane.mode == FlightMode.GOREV:
            self._tick_gorev()
        elif self.plane.mode == FlightMode.EVE_DON:
            transition_msg = self._tick_eve_don()
        elif self.plane.mode == FlightMode.INIS:
            transition_msg = self._tick_inis()
        
        return transition_msg
    
    def _tick_kalkis(self) -> Optional[str]:
        """KALKIS modunda irtifa arttır, hedefe ulaşınca SEYIR'e geç."""
        self.plane.altitude += CLIMB_RATE_MPS
        self.plane.speed = CLIMB_RATE_MPS  # tırmanış hızı
        
        if self.plane.altitude >= self.plane.target_altitude - ALTITUDE_TOLERANCE:
            self.plane.altitude = self.plane.target_altitude
            self.plane.mode = FlightMode.SEYIR
            self.plane.speed = CRUISE_SPEED_MPS
            return (
                f"[OTOMATİK] Hedef irtifa ({self.plane.target_altitude:.0f}m) "
                f"yakalandı. Mod: KALKIS → SEYIR"
            )
        return None
    
    def _tick_seyir(self) -> None:
        """SEYIR modunda sabit irtifada hareket et (basit: kuzeye doğru)."""
        # Çok basit bir konum güncellemesi: enlem yavaşça artar
        # (Gerçekçilik hedeflenmiyor, talimat gereği)
        self.plane.latitude += 0.0001
    
    def _tick_gorev(self) -> None:
        """GOREV modunda hareket eder (basit simülasyon)."""
        self.plane.longitude += 0.0001
    
    def _tick_eve_don(self) -> Optional[str]:
        """
        EVE_DON modunda home koordinatlarına doğru hareket.
        Home'a yeterince yaklaşınca otomatik INIS başlatılır.
        """
        # Home'a doğru basit lineer hareket
        lat_diff = self.plane.home_latitude - self.plane.latitude
        lon_diff = self.plane.home_longitude - self.plane.longitude
        
        step = 0.0002
        if abs(lat_diff) > step:
            self.plane.latitude += step if lat_diff > 0 else -step
        else:
            self.plane.latitude = self.plane.home_latitude
        
        if abs(lon_diff) > step:
            self.plane.longitude += step if lon_diff > 0 else -step
        else:
            self.plane.longitude = self.plane.home_longitude
        
        # Home'a ulaşıldı mı?
        if (self.plane.latitude == self.plane.home_latitude and
            self.plane.longitude == self.plane.home_longitude):
            self.plane.mode = FlightMode.INIS
            return "[OTOMATİK] Home'a ulaşıldı. Mod: EVE_DON → INIS"
        return None
    
    def _tick_inis(self) -> Optional[str]:
        """INIS modunda irtifa azalt, yere değince YERDE moduna geç."""
        self.plane.altitude = max(GROUND_ALTITUDE, self.plane.altitude - DESCENT_RATE_MPS)
        self.plane.speed = max(0.0, self.plane.speed - 2.0)
        
        if self.plane.altitude <= GROUND_ALTITUDE + ALTITUDE_TOLERANCE:
            self.plane.altitude = GROUND_ALTITUDE
            self.plane.speed = 0.0
            self.plane.mode = FlightMode.YERDE
            return "[OTOMATİK] Yere temas sağlandı. Mod: INIS → YERDE"
        return None
    
    # ---------- YARDIMCILAR ----------
    
    def _help_text(self) -> str:
        """YARDIM komutu için komut listesi."""
        return (
            "Komutlar:\n"
            "  KALKIS <irtifa>M - Belirtilen irtifaya kalkış (örn: KALKIS 100M)\n"
            "  SEYIR            - Seyir moduna geç\n"
            "  GOREV            - Görev moduna geç (SEYIR'den)\n"
            "  INIS [BASLAT]    - İniş başlat\n"
            "  EVE_DON / RTL    - Home koordinatına dön\n"
            "  DURUM / STATUS   - Anlık telemetriyi göster\n"
            "  YARDIM / ?       - Bu listeyi göster\n"
            "  CIKIS / EXIT     - Programdan çık"
        )
