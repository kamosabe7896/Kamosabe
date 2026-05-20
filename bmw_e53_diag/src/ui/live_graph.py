"""
Grafik canlı veri widget'ı - pyqtgraph ile gerçek zamanlı.
"""
import logging
from collections import deque
from typing import Dict
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QSplitter
)
from PyQt6.QtCore import Qt
import pyqtgraph as pg

logger = logging.getLogger(__name__)


# Koyu otomotiv tema
pg.setConfigOption("background", "#13181c")
pg.setConfigOption("foreground", "#e8eef2")
pg.setConfigOption("antialias", True)


class LiveGraph(QWidget):
    """Seçilen PID'leri canlı çizen widget."""

    GRAPH_COLORS = ["#d4861f", "#3ca56a", "#3a8ec4", "#e22718", "#a060c4",
                    "#e0a420", "#1c69d4", "#d44848", "#a3afba", "#ffb84d"]
    MAX_POINTS = 120  # ~60 sn @ 2 Hz

    def __init__(self, parent=None):
        super().__init__(parent)
        self.curves = {}            # pid_id -> PlotCurveItem
        self.data_buffers = {}      # pid_id -> (deque_x, deque_y)
        self.t = 0
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Üst kontrol
        ctrl_row = QHBoxLayout()
        lbl = QLabel("Aktif Grafikler:")
        lbl.setStyleSheet("color: #d4861f; font-weight: 600;")
        ctrl_row.addWidget(lbl)
        self.active_count_lbl = QLabel("0")
        self.active_count_lbl.setStyleSheet("color: #e8eef2;")
        ctrl_row.addWidget(self.active_count_lbl)
        ctrl_row.addStretch(1)
        self.btn_clear = QPushButton("Grafiği Temizle")
        self.btn_clear.clicked.connect(self.clear_all)
        ctrl_row.addWidget(self.btn_clear)
        layout.addLayout(ctrl_row)

        # Grafik
        self.plot = pg.PlotWidget()
        self.plot.showGrid(x=True, y=True, alpha=0.3)
        self.plot.setLabel("bottom", "Zaman (örnek no)")
        self.plot.setLabel("left", "Değer")
        self.legend = self.plot.addLegend(offset=(10, 10))
        self.plot.getPlotItem().getViewBox().setBorder(pg.mkPen("#2a333a"))
        layout.addWidget(self.plot, 1)

    def update_data(self, data_list: list):
        """Yeni veri listesi geldiğinde grafiği güncelle.
        data_list: [{id, isim, deger, birim}, ...]
        """
        self.t += 1
        for item in data_list:
            pid = item["id"]
            val = item.get("deger")
            if val is None:
                continue
            if pid not in self.data_buffers:
                continue  # Bu PID aktif değil
            xb, yb = self.data_buffers[pid]
            xb.append(self.t)
            yb.append(float(val))
            self.curves[pid].setData(list(xb), list(yb))

    def toggle_pid(self, pid_id: str, name: str, unit: str) -> bool:
        """PID'i grafiğe ekle/çıkar. Aktif olup olmadığını döndürür."""
        if pid_id in self.curves:
            # Çıkar
            self.plot.removeItem(self.curves[pid_id])
            del self.curves[pid_id]
            del self.data_buffers[pid_id]
            self.active_count_lbl.setText(str(len(self.curves)))
            return False

        # Ekle
        color = self.GRAPH_COLORS[len(self.curves) % len(self.GRAPH_COLORS)]
        curve = self.plot.plot(
            pen=pg.mkPen(color, width=2),
            name=f"{name} ({unit})",
        )
        self.curves[pid_id] = curve
        self.data_buffers[pid_id] = (
            deque(maxlen=self.MAX_POINTS),
            deque(maxlen=self.MAX_POINTS),
        )
        self.active_count_lbl.setText(str(len(self.curves)))
        return True

    def clear_all(self):
        for pid in list(self.curves.keys()):
            self.plot.removeItem(self.curves[pid])
        self.curves.clear()
        self.data_buffers.clear()
        self.t = 0
        self.active_count_lbl.setText("0")
