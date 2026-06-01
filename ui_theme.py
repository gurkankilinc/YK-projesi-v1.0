"""
YKİ (Yer Kontrol İstasyonu) - Faz 5
UI sabitleri: Genişletilmiş renk paleti ve Unicode semboller.
"""


class Theme:
    """
    Siyah-sarı temaya özel renk paleti.
    ANSI escape codes - 256 renk modunda daha kontrollü tonlar.
    """
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    
    # ----- Sarı tonları (birincil renk ailesi) -----
    PRIMARY = "\033[38;5;220m"      # parlak altın sarısı - aktif değerler
    SECONDARY = "\033[38;5;178m"    # mat sarı - çerçeveler, etiketler  
    ACCENT = "\033[38;5;226m"       # parlak limon sarısı - başlıklar
    
    # ----- Gri tonları (ikincil) -----
    GRAY = "\033[38;5;244m"         # orta gri - yardımcı bilgi
    DARK_GRAY = "\033[38;5;238m"    # koyu gri - boş alanlar, pasif
    
    # ----- Uyarı renkleri (sadece kritik durumlar) -----
    DANGER = "\033[38;5;196m"       # parlak kırmızı - kritik
    WARNING = "\033[38;5;208m"      # turuncu - uyarı
    SUCCESS = "\033[38;5;82m"       # parlak yeşil - başarı
    
    # ----- Arka planlar -----
    BG_BLACK = "\033[48;5;232m"     # gerçek siyah
    BG_DARK = "\033[48;5;234m"      # çok koyu gri (kart arka planı)


class Symbol:
    """Unicode sembol koleksiyonu - bilgi yoğunluğunu artırır."""
    
    # Mod sembolleri
    UP_ARROW = "▲"          # tırmanış
    DOWN_ARROW = "▼"        # alçalış
    RIGHT_ARROW = "►"       # ileri/seyir
    HOME_ARROW = "◄"        # eve dönüş
    DOT_FILLED = "◉"        # aktif
    DOT_EMPTY = "◯"         # pasif
    
    # Olay sembolleri
    EVENT = "⚡"            # otomatik olay
    WARNING = "⚠"           # uyarı
    SUCCESS = "✓"           # başarı
    ERROR = "✗"             # hata
    INFO = "ℹ"              # bilgi
    
    # Çerçeve karakterleri
    BOX_TL = "╔"   # top-left
    BOX_TR = "╗"   # top-right
    BOX_BL = "╚"   # bottom-left
    BOX_BR = "╝"   # bottom-right
    BOX_H = "═"    # horizontal
    BOX_V = "║"    # vertical
    BOX_ML = "╠"   # middle-left (T)
    BOX_MR = "╣"   # middle-right (T)
    
    # İnce çerçeve (iç bölmeler için)
    THIN_H = "─"
    THIN_V = "│"
    THIN_LEFT_T = "├"
    THIN_RIGHT_T = "┤"
    
    # Bar karakterleri
    BAR_FULL = "█"
    BAR_EMPTY = "░"
    BAR_HALF = "▒"
