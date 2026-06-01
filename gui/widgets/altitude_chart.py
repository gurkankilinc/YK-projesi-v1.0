"""İrtifa grafiği: son 60 saniyenin irtifa eğrisi."""

from collections import deque

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCharts import QChart, QChartView, QLineSeries, QValueAxis
from PyQt6.QtGui import QColor, QPen, QPainter
from PyQt6.QtCore import Qt

MAX_POINTS = 60   # son 60 saniye


class AltitudeChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("chartContainer")

        self._data: deque[float] = deque(maxlen=MAX_POINTS)
        self._series = QLineSeries()

        # Çizgi stili
        pen = QPen(QColor("#f5c400"))
        pen.setWidth(2)
        self._series.setPen(pen)

        # Eksenler
        self._axis_x = QValueAxis()
        self._axis_x.setRange(0, MAX_POINTS)
        self._axis_x.setLabelFormat("")
        self._axis_x.setLabelsColor(QColor("#5a4a00"))
        self._axis_x.setGridLineColor(QColor("#1e1e00"))
        self._axis_x.setTitleText("")

        self._axis_y = QValueAxis()
        self._axis_y.setRange(0, 200)
        self._axis_y.setLabelFormat("%d m")
        self._axis_y.setLabelsColor(QColor("#a08800"))
        self._axis_y.setGridLineColor(QColor("#1e1e00"))
        self._axis_y.setTickCount(5)

        # Chart
        chart = QChart()
        chart.addSeries(self._series)
        chart.addAxis(self._axis_x, Qt.AlignmentFlag.AlignBottom)
        chart.addAxis(self._axis_y, Qt.AlignmentFlag.AlignLeft)
        self._series.attachAxis(self._axis_x)
        self._series.attachAxis(self._axis_y)
        chart.setBackgroundBrush(QColor("#0a0a0a"))
        chart.setPlotAreaBackgroundBrush(QColor("#0a0a0a"))
        chart.setPlotAreaBackgroundVisible(True)
        chart.legend().hide()
        chart.setMargins(__import__('PyQt6.QtCore', fromlist=['QMargins']).QMargins(4, 4, 4, 4))

        view = QChartView(chart)
        view.setRenderHint(QPainter.RenderHint.Antialiasing)
        view.setBackgroundBrush(QColor("#0a0a0a"))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(4)

        title = QLabel("İRTİFA GRAFİĞİ  /  SON 60s")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
        layout.addWidget(view)

    def add_point(self, altitude: float):
        self._data.append(altitude)

        self._series.clear()
        for i, val in enumerate(self._data):
            self._series.append(i, val)

        # Y eksenini dinamik güncelle
        max_alt = max(self._data) if self._data else 200
        self._axis_y.setRange(0, max(max_alt * 1.2, 50))
