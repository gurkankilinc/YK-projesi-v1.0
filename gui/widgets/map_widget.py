"""2D harita: grid üzerinde uçağın konumunu gösterir."""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QFont

# İstanbul merkezi referans koordinatı
HOME_LAT = 41.0082
HOME_LON = 28.9784

# Haritanın kapsadığı derece aralığı
LAT_RANGE = 0.05
LON_RANGE = 0.08

GRID_LINES = 6


class MapWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("mapWidget")
        self.setMinimumSize(260, 220)

        self._lat = HOME_LAT
        self._lon = HOME_LON
        self._home_lat = HOME_LAT
        self._home_lon = HOME_LON

        # Başlık
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 4, 6, 4)
        title = QLabel("KONUM  /  2D GRİD")
        title.setObjectName("sectionTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(title)
        layout.addStretch()

    def update_position(self, lat: float, lon: float):
        self._lat = lat
        self._lon = lon
        self.update()   # paintEvent'i tetikle

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Çizim alanı (başlık için üstten boşluk bırak)
        margin = 28
        w = self.width()  - 16
        h = self.height() - margin - 8
        ox, oy = 8, margin   # origin (sol üst)

        # --- Grid ---
        pen = QPen(QColor("#1e1e00"))
        pen.setWidth(1)
        p.setPen(pen)

        for i in range(GRID_LINES + 1):
            x = ox + int(i * w / GRID_LINES)
            y = oy + int(i * h / GRID_LINES)
            p.drawLine(x, oy, x, oy + h)
            p.drawLine(ox, y, ox + w, y)

        # --- Home noktası ---
        hx, hy = self._to_px(self._home_lat, self._home_lon, ox, oy, w, h)
        p.setPen(QPen(QColor("#3a3000"), 1))
        p.setBrush(QBrush(QColor("#3a3000")))
        p.drawEllipse(QPointF(hx, hy), 5, 5)

        # Home etiketi
        p.setPen(QPen(QColor("#5a4a00")))
        p.setFont(QFont("Consolas", 8))
        p.drawText(int(hx) + 7, int(hy) + 4, "HOME")

        # --- Uçak noktası ---
        ax, ay = self._to_px(self._lat, self._lon, ox, oy, w, h)

        # Dış halka
        p.setPen(QPen(QColor("#f5c400"), 2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(ax, ay), 9, 9)

        # İç dolu nokta
        p.setBrush(QBrush(QColor("#f5c400")))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QPointF(ax, ay), 4, 4)

        # Koordinat metni
        p.setPen(QPen(QColor("#a08800")))
        p.setFont(QFont("Consolas", 8))
        coord = f"{self._lat:.4f}N  {self._lon:.4f}E"
        p.drawText(ox + 2, oy + h + 14, coord)

        p.end()

    def _to_px(self, lat, lon, ox, oy, w, h):
        """Koordinatı piksel konumuna çevirir."""
        lat_min = HOME_LAT - LAT_RANGE / 2
        lon_min = HOME_LON - LON_RANGE / 2
        x = ox + (lon - lon_min) / LON_RANGE * w
        y = oy + (1 - (lat - lat_min) / LAT_RANGE) * h   # Y ekseni ters
        # Sınırlar içinde tut
        x = max(ox, min(ox + w, x))
        y = max(oy, min(oy + h, y))
        return x, y
