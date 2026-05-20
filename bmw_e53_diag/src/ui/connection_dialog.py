"""
Bağlantı seçim diyaloğu - K+DCAN veya Bluetooth ELM327.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QRadioButton, QButtonGroup, QGroupBox, QMessageBox
)
from PyQt6.QtCore import Qt
from src.protocol.port_scanner import list_serial_ports


class ConnectionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Bağlantı Ayarları")
        self.setMinimumWidth(520)
        self.selected_port = None
        self.selected_transport = "elm327"

        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("ARAÇLA BAĞLANTI")
        title.setObjectName("section")
        layout.addWidget(title)

        info = QLabel(
            "Aracın OBD-II soketine bağladığınız adaptörü seçin.\n"
            "• K+DCAN kablo → FTDI tabanlı USB seri port\n"
            "• Bluetooth ELM327 → Önce Windows'tan eşleştirin"
        )
        info.setStyleSheet("color: #a3afba; padding: 6px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        # Adaptör türü
        type_box = QGroupBox("ADAPTÖR TÜRÜ")
        type_layout = QHBoxLayout(type_box)
        self.btn_group = QButtonGroup(self)
        self.rb_elm = QRadioButton("ELM327 (Bluetooth/USB)")
        self.rb_elm.setChecked(True)
        self.rb_kdcan = QRadioButton("K+DCAN Kablo (FTDI)")
        self.btn_group.addButton(self.rb_elm, 0)
        self.btn_group.addButton(self.rb_kdcan, 1)
        type_layout.addWidget(self.rb_elm)
        type_layout.addWidget(self.rb_kdcan)
        layout.addWidget(type_box)

        # Port seçimi
        port_box = QGroupBox("PORT")
        port_layout = QVBoxLayout(port_box)
        port_row = QHBoxLayout()
        self.port_combo = QComboBox()
        port_row.addWidget(self.port_combo, 1)
        self.btn_refresh = QPushButton("Yenile")
        self.btn_refresh.clicked.connect(self.refresh_ports)
        port_row.addWidget(self.btn_refresh)
        port_layout.addLayout(port_row)
        self.port_info = QLabel("")
        self.port_info.setStyleSheet("color: #a3afba; padding-top: 4px;")
        port_layout.addWidget(self.port_info)
        layout.addWidget(port_box)

        # Eylem butonları
        action_row = QHBoxLayout()
        action_row.addStretch(1)
        btn_cancel = QPushButton("İptal")
        btn_cancel.clicked.connect(self.reject)
        action_row.addWidget(btn_cancel)
        btn_ok = QPushButton("Bağlan")
        btn_ok.setObjectName("primary")
        btn_ok.clicked.connect(self.on_ok)
        action_row.addWidget(btn_ok)
        layout.addLayout(action_row)

        self.port_combo.currentIndexChanged.connect(self.on_port_change)
        self.refresh_ports()

    def refresh_ports(self):
        self.port_combo.clear()
        ports = list_serial_ports()
        if not ports:
            self.port_combo.addItem("Hiç seri port bulunamadı")
            self.port_combo.setEnabled(False)
            return
        self.port_combo.setEnabled(True)
        for p in ports:
            label = f"{p['device']} — {p['kind']}"
            self.port_combo.addItem(label, userData=p)
        self.on_port_change(0)

    def on_port_change(self, idx):
        data = self.port_combo.itemData(idx)
        if data:
            self.port_info.setText(
                f"Açıklama: {data['description']}  •  Üretici: {data['manufacturer']}"
            )
            # Adaptör türünü tahmin et
            if "FTDI" in data["kind"]:
                self.rb_kdcan.setChecked(True)
            elif "ELM" in data["kind"] or "Bluetooth" in data["kind"]:
                self.rb_elm.setChecked(True)
        else:
            self.port_info.setText("")

    def on_ok(self):
        data = self.port_combo.currentData()
        if not data:
            QMessageBox.warning(self, "Hata", "Geçerli bir port seçin")
            return
        self.selected_port = data["device"]
        self.selected_transport = "kdcan" if self.rb_kdcan.isChecked() else "elm327"
        self.accept()
