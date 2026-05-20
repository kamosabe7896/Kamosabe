"""
Başlangıçta araç profili seçim diyaloğu.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QFrame
)
from PyQt6.QtCore import Qt
from src.data.vehicles import list_profiles, get_profile


class VehicleSelectDialog(QDialog):
    def __init__(self, parent=None, current_code: str = None):
        super().__init__(parent)
        self.setWindowTitle("Araç Profili Seç — Kemosabe BMW Suite")
        self.setMinimumSize(720, 480)
        self.selected_code = None

        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(32, 24, 32, 24)

        title = QLabel("ARAÇ PROFİLİNİZİ SEÇİN")
        title.setObjectName("title")
        title.setStyleSheet("color: #d4861f; font-size: 20pt; font-weight: 800; letter-spacing: 3px;")
        layout.addWidget(title)

        subtitle = QLabel("Her BMW E-serisi modeli için özelleştirilmiş modül haritası ve teşhis profilleri")
        subtitle.setStyleSheet("color: #a3afba; font-size: 10pt;")
        layout.addWidget(subtitle)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background-color: #d4861f; max-height: 1px;")
        layout.addWidget(sep)

        # Araç listesi
        self.vehicle_list = QListWidget()
        self.vehicle_list.setStyleSheet("""
            QListWidget::item {
                padding: 14px 18px;
                border-bottom: 1px solid #2a333a;
            }
            QListWidget::item:hover {
                background-color: #232b32;
            }
            QListWidget::item:selected {
                background-color: #d4861f;
                color: #0a0d10;
                font-weight: 700;
            }
        """)

        for prof in list_profiles():
            txt = (
                f"  {prof['ikon']}   {prof['ad']}\n"
                f"      ‹  {prof['yillar']}  •  {prof['tip']}  •  "
                f"{prof['modul_sayisi']} modül  ›"
            )
            item = QListWidgetItem(txt)
            item.setData(Qt.ItemDataRole.UserRole, prof["code"])
            self.vehicle_list.addItem(item)
            if current_code and current_code == prof["code"]:
                self.vehicle_list.setCurrentItem(item)

        if self.vehicle_list.currentRow() < 0:
            self.vehicle_list.setCurrentRow(0)

        self.vehicle_list.itemDoubleClicked.connect(self.on_select)
        layout.addWidget(self.vehicle_list, 1)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        btn_cancel = QPushButton("İptal")
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)
        btn_ok = QPushButton("Aracı Seç")
        btn_ok.setObjectName("primary")
        btn_ok.setMinimumWidth(140)
        btn_ok.clicked.connect(lambda: self.on_select(self.vehicle_list.currentItem()))
        btn_row.addWidget(btn_ok)
        layout.addLayout(btn_row)

        note = QLabel(
            "Her profil, o modelin motor seçenekleri (M52/M54/N62/M57 vb.) ve "
            "modül adresleriyle gelir. KWP2000 protokol motoru tüm modellerde aynıdır."
        )
        note.setStyleSheet("color: #6b7882; font-size: 9pt; padding-top: 8px;")
        note.setWordWrap(True)
        layout.addWidget(note)

    def on_select(self, item):
        if not item:
            return
        self.selected_code = item.data(Qt.ItemDataRole.UserRole)
        self.accept()
