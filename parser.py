"""
YKİ (Yer Kontrol İstasyonu) - Faz 2
Komut ayrıştırıcı: Kullanıcıdan gelen metin komutları
yapılandırılmış Command nesnelerine çevirir.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class CommandType(Enum):
    """Desteklenen komut tipleri."""
    KALKIS = "KALKIS"
    SEYIR = "SEYIR"
    INIS_BASLAT = "INIS_BASLAT"
    EVE_DON = "EVE_DON"
    GOREV = "GOREV"
    DURUM = "DURUM"
    YARDIM = "YARDIM"
    CIKIS = "CIKIS"


# Hangi komutların parametre aldığını tanımlayan set.
# İleride başka komutlar parametre alırsa buraya ekleriz.
COMMANDS_REQUIRING_PARAMETER = {CommandType.KALKIS}


# Kullanıcının yazabileceği alternatif yazımları normalize eden tablo.
# Sol taraf: kullanıcının yazabileceği varyant
# Sağ taraf: bizim enum karşılığımız
COMMAND_ALIASES = {
    "KALKIS": CommandType.KALKIS,
    "KALKIŞ": CommandType.KALKIS,        # Türkçe karakterli yazım
    "SEYIR": CommandType.SEYIR,
    "SEYİR": CommandType.SEYIR,
    "INIS": CommandType.INIS_BASLAT,
    "İNİŞ": CommandType.INIS_BASLAT,
    "INIS_BASLAT": CommandType.INIS_BASLAT,
    "İNİŞ_BAŞLAT": CommandType.INIS_BASLAT,
    "EVE_DON": CommandType.EVE_DON,
    "EVE_DÖN": CommandType.EVE_DON,
    "RTL": CommandType.EVE_DON,          # Pilotaj jargonu: Return To Launch
    "GOREV": CommandType.GOREV,
    "GÖREV": CommandType.GOREV,
    "DURUM": CommandType.DURUM,
    "STATUS": CommandType.DURUM,
    "YARDIM": CommandType.YARDIM,
    "HELP": CommandType.YARDIM,
    "?": CommandType.YARDIM,
    "CIKIS": CommandType.CIKIS,
    "ÇIKIŞ": CommandType.CIKIS,
    "EXIT": CommandType.CIKIS,
    "QUIT": CommandType.CIKIS,
}


@dataclass
class Command:
    """Ayrıştırılmış komutun yapılandırılmış temsili."""
    type: CommandType
    parameter: Optional[float] = None
    
    def __str__(self) -> str:
        if self.parameter is not None:
            return f"{self.type.value}({self.parameter})"
        return self.type.value


class ParseError(Exception):
    """Komut ayrıştırma sırasında oluşan hatalar için özel exception."""
    pass


class CommandParser:
    """
    Metin tabanlı komutları Command nesnelerine çevirir.
    
    Sorumluluğu sadece SÖZDİZİMİDİR (syntax).
    'Bu komut şu an çalıştırılabilir mi?' sorusu FSM'in işidir.
    """
    
    def parse(self, raw_text: str) -> Command:
        """
        Ham metni Command nesnesine çevirir.
        
        Args:
            raw_text: Kullanıcıdan gelen ham metin (örn: "KALKIS 100M")
        
        Returns:
            Ayrıştırılmış Command nesnesi
        
        Raises:
            ParseError: Girdi geçersizse veya bilinmeyen bir komutsa
        """
        # 1. Boş girdi kontrolü
        if not raw_text or not raw_text.strip():
            raise ParseError("Boş komut girilemez.")
        
        # 2. Normalize: boşlukları temizle, büyük harfe çevir
        normalized = raw_text.strip().upper()
        
        # 3. Boşluğa göre böl: ilk token komut, kalan tokenlar parametre
        tokens = normalized.split()
        command_token = tokens[0]
        parameter_tokens = tokens[1:]
        
        # 4. Komut tokenini enum'a çevir
        if command_token not in COMMAND_ALIASES:
            raise ParseError(
                f"Bilinmeyen komut: '{command_token}'. "
                f"Komut listesi için 'YARDIM' yazın."
            )
        command_type = COMMAND_ALIASES[command_token]
        
        # 5. Parametre işleme
        parameter = self._parse_parameter(command_type, parameter_tokens)
        
        return Command(type=command_type, parameter=parameter)
    
    def _parse_parameter(
        self,
        command_type: CommandType,
        parameter_tokens: list[str]
    ) -> Optional[float]:
        """Komut tipine göre parametreyi işler ve doğrular."""
        
        needs_param = command_type in COMMANDS_REQUIRING_PARAMETER
        has_param = len(parameter_tokens) > 0
        
        # Durum 1: Parametre gerekli ama yok
        if needs_param and not has_param:
            raise ParseError(
                f"{command_type.value} komutu için parametre gerekli. "
                f"Örnek: '{command_type.value} 100M'"
            )
        
        # Durum 2: Parametre gerekmiyor ama verilmiş -> sadece uyarı, hata değil
        # (Kullanıcı 'DURUM şimdi' yazsa bile çalışsın, sadece 'şimdi'yi yoksay)
        if not needs_param:
            return None
        
        # Durum 3: Parametre gerekli ve var -> parse et
        # İlk parametreyi al, sonundaki 'M' harfini temizle (100M -> 100)
        raw_value = parameter_tokens[0]
        if raw_value.endswith("M"):
            raw_value = raw_value[:-1]
        
        try:
            value = float(raw_value)
        except ValueError:
            raise ParseError(
                f"Geçersiz parametre değeri: '{parameter_tokens[0]}'. "
                f"Sayısal bir değer bekleniyor (örn: 100 veya 100M)."
            )
        
        # KALKIS özelinde mantık kontrolü: irtifa pozitif olmalı
        if command_type == CommandType.KALKIS and value <= 0:
            raise ParseError(
                f"KALKIS irtifası pozitif olmalıdır. Girilen: {value}"
            )
        
        return value
