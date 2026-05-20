"""
Kemosabe X5 — Ana pencere.
"""
import logging
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QListWidget, QListWidgetItem, QPushButton, QTabWidget,
    QStatusBar, QMessageBox, QSplitter, QStackedWidget, QFrame
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from src.data.vehicles import get_profile, list_profiles
from src.modules.base import Module
from src.ui.connection_dialog import ConnectionDialog
from src.ui.module_tab import ModuleTab
from src.ui.vehicle_select import VehicleSelectDialog
from src.protocol.elm327 import ELM327Transport
from src.protocol.kdcan import KDCANTransport

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self, initial_vehicle_code: str = "E53"):
        super().__init__()
        self.setWindowTitle("Kemosabe X5 — BMW E-Serisi Teşhis Merkezi")
        self.resize(1400, 850)

        self.transport = None
        self.transport_type = None
        self.transport_port = None
        self.module_tabs = {}
        self.current_profile = get_profile(initial_vehicle_code) or get_profile("E53")

        self._build_ui()
        self._apply_profile()
        self._update_connection_state()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setSpacing(0)
        root.setContentsMargins(0, 0, 0, 0)

        # ---------- Üst banner ----------
        banner = QFrame()
        banner.setStyleSheet(
            "background-color: #0a0d10; "
            "border-bottom: 2px solid #d4861f;"
        )
        banner_lay = QHBoxLayout(banner)
        banner_lay.setContentsMargins(24, 16, 24, 16)

        title_block = QVBoxLayout()
        title = QLabel("KEMOSABE X5")
        title.setObjectName("title")
        self.subtitle_label = QLabel("‹ Profesyonel Teşhis Sistemi ›")
        self.subtitle_label.setObjectName("subtitle")
        title_block.addWidget(title)
        title_block.addWidget(self.subtitle_label)
        banner_lay.addLayout(title_block)
        banner_lay.addStretch(1)

        # Araç değiştirme butonu
        self.btn_vehicle = QPushButton("Araç")
        self.btn_vehicle.setMinimumWidth(160)
        self.btn_vehicle.clicked.connect(self.change_vehicle)
        banner_lay.addWidget(self.btn_vehicle)

        # Bağlantı kontrol
        self.btn_connect = QPushButton("Araca Bağlan")
        self.btn_connect.setObjectName("primary")
        self.btn_connect.setMinimumWidth(200)
        self.btn_connect.clicked.connect(self.open_connection_dialog)
        banner_lay.addWidget(self.btn_connect)

        root.addWidget(banner)

        # ---------- Ana içerik: sol modül listesi + sağ sekmeler ----------
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Sol panel - modül listesi
        left_panel = QWidget()
        left_panel.setStyleSheet("background-color: #13181c;")
        left_lay = QVBoxLayout(left_panel)
        left_lay.setContentsMargins(16, 16, 16, 16)
        left_lay.setSpacing(8)

        left_title = QLabel("MODÜLLER")
        left_title.setObjectName("section")
        left_lay.addWidget(left_title)

        self.module_list = QListWidget()
        self.module_list.setMinimumWidth(280)
        self.module_list.itemDoubleClicked.connect(self.on_module_open)
        left_lay.addWidget(self.module_list, 1)

        btn_open = QPushButton("Seçili Modülü Aç")
        btn_open.clicked.connect(lambda: self.on_module_open(self.module_list.currentItem()))
        left_lay.addWidget(btn_open)

        info_label = QLabel(
            "Modülü çift tıklayarak açın.\n"
            "Önce 'Araca Bağlan' ile adaptörü seçin."
        )
        info_label.setStyleSheet("color: #a3afba; font-size: 9pt; padding-top: 8px;")
        info_label.setWordWrap(True)
        left_lay.addWidget(info_label)

        splitter.addWidget(left_panel)

        # Sağ panel - sekmeler
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self.on_tab_close)
        self.tab_widget.setDocumentMode(True)

        # Karşılama sekmesi
        welcome = self._build_welcome()
        self.tab_widget.addTab(welcome, "  Ana Sayfa  ")

        splitter.addWidget(self.tab_widget)
        splitter.setSizes([320, 1080])
        splitter.setHandleWidth(1)
        root.addWidget(splitter, 1)

        # ---------- Durum çubuğu ----------
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status_conn = QLabel("● Bağlı değil")
        self.status_conn.setStyleSheet("color: #d44848; font-weight: 600;")
        self.status.addPermanentWidget(self.status_conn)
        self.status_voltage = QLabel("")
        self.status.addPermanentWidget(self.status_voltage)
        self.status.showMessage("Kemosabe X5 hazır. Bir adaptör bağlayıp 'Araca Bağlan' butonuna basın.")

    def _build_welcome(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(48, 36, 48, 36)
        v.setSpacing(16)

        self.welcome_title = QLabel("HOŞ GELDİNİZ")
        self.welcome_title.setStyleSheet("color: #d4861f; font-size: 28pt; font-weight: 800; letter-spacing: 4px;")
        v.addWidget(self.welcome_title)

        self.welcome_sub = QLabel("")
        self.welcome_sub.setStyleSheet("color: #e8eef2; font-size: 12pt;")
        v.addWidget(self.welcome_sub)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background-color: #d4861f; max-height: 1px;")
        v.addWidget(sep)

        steps = QLabel(
            "<div style='line-height: 180%;'>"
            "<b style='color:#d4861f;'>1.</b> &nbsp;OBD-II adaptörünüzü (K+DCAN kablo veya Bluetooth ELM327) araca takın.<br>"
            "<b style='color:#d4861f;'>2.</b> &nbsp;Kontağı 2. konuma getirin (motor çalışmasa da olur).<br>"
            "<b style='color:#d4861f;'>3.</b> &nbsp;Bluetooth ELM327 kullanıyorsanız Windows'tan eşleştirin.<br>"
            "<b style='color:#d4861f;'>4.</b> &nbsp;<b>Araca Bağlan</b> butonuna basın, doğru portu seçin.<br>"
            "<b style='color:#d4861f;'>5.</b> &nbsp;Soldan istediğiniz modülü çift tıklayarak açın."
            "</div>"
        )
        steps.setStyleSheet("color: #e8eef2; font-size: 11pt; padding: 16px;")
        steps.setTextFormat(Qt.TextFormat.RichText)
        v.addWidget(steps)

        self.modules_label = QLabel("DESTEKLENEN MODÜLLER")
        self.modules_label.setObjectName("section")
        v.addWidget(self.modules_label)

        self.modules_lbl = QLabel("")
        self.modules_lbl.setTextFormat(Qt.TextFormat.RichText)
        v.addWidget(self.modules_lbl)

        v.addStretch(1)

        warn = QLabel(
            "⚠  Kemosabe X5 BMW AG ile ilişkili değildir. INPA/ISTA tescilli yazılımlar olup bu uygulamada kullanılmamıştır. "
            "Açık kaynak KWP2000 (ISO 14230) standardı ve topluluk tarafından dokümante edilmiş modül bilgileri kullanılır."
        )
        warn.setStyleSheet("color: #6b7882; font-size: 9pt; padding-top: 16px; border-top: 1px solid #2a333a;")
        warn.setWordWrap(True)
        v.addWidget(warn)

        return w

    def _apply_profile(self):
        """Profil değiştiğinde modül listesi, başlık ve hoş geldin ekranını yenile."""
        prof = self.current_profile
        # Banner
        self.subtitle_label.setText(f"{prof['ikon']}  {prof['ad']}  ‹ {prof['yillar']} ›")
        self.btn_vehicle.setText(f"Araç: {prof['code']}")
        self.setWindowTitle(f"Kemosabe X5 — {prof['ad']} Teşhis Merkezi")

        # Modül listesi
        self.module_list.clear()
        for key, info in prof["modules"].items():
            item = QListWidgetItem(info["name"])
            item.setData(Qt.ItemDataRole.UserRole, key)
            item.setToolTip(info.get("description", ""))
            self.module_list.addItem(item)

        # Welcome
        self.welcome_sub.setText(
            f"{prof['ad']} ({prof['yillar']}) için Türkçe tam modül teşhisi"
        )
        modules_text = "<table style='color:#e8eef2;'>"
        for info in list(prof["modules"].values())[:14]:
            modules_text += (
                f"<tr><td style='color:#d4861f; padding:4px 16px 4px 0;'>▸ {info['short']:<6}</td>"
                f"<td style='padding:4px 8px;'>{info['name']}</td></tr>"
            )
        modules_text += "</table>"
        self.modules_lbl.setText(modules_text)

    def change_vehicle(self):
        """Araç profili değiştir."""
        # Eğer aktif bağlantı/modül sekmesi varsa uyar
        if self.module_tabs or self.transport:
            reply = QMessageBox.question(
                self, "Onay",
                "Araç değişikliği aktif tüm modülleri ve bağlantıyı kapatacak. Devam?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
            self._disconnect_transport()
            # Tüm modül sekmelerini kapat
            for k, tab in list(self.module_tabs.items()):
                idx = self.tab_widget.indexOf(tab)
                if idx >= 0:
                    self.tab_widget.removeTab(idx)
            self.module_tabs.clear()

        dlg = VehicleSelectDialog(self, current_code=self.current_profile["code"])
        if dlg.exec() == VehicleSelectDialog.DialogCode.Accepted and dlg.selected_code:
            self.current_profile = get_profile(dlg.selected_code)
            self._apply_profile()

    # ---------- Bağlantı yönetimi ----------
    def open_connection_dialog(self):
        if self.transport:
            self._disconnect_transport()
            return

        dlg = ConnectionDialog(self)
        if dlg.exec() != ConnectionDialog.DialogCode.Accepted:
            return

        self.status.showMessage(f"Bağlanılıyor: {dlg.selected_port}...")
        try:
            if dlg.selected_transport == "kdcan":
                self.transport = KDCANTransport(dlg.selected_port)
            else:
                self.transport = ELM327Transport(dlg.selected_port)
            self.transport.connect()
            self.transport_type = dlg.selected_transport
            self.transport_port = dlg.selected_port
            self._update_connection_state(connected=True)

            # Voltaj göstergesini başlat (sadece ELM327)
            if isinstance(self.transport, ELM327Transport):
                self._voltage_timer = QTimer(self)
                self._voltage_timer.timeout.connect(self._update_voltage)
                self._voltage_timer.start(5000)
                self._update_voltage()

        except Exception as e:
            logger.exception("Bağlantı hatası:")
            QMessageBox.critical(
                self, "Bağlantı Hatası",
                f"Adaptöre bağlanılamadı:\n\n{e}\n\n"
                f"• Doğru portu seçtiğinizden emin olun\n"
                f"• Adaptörün araca takılı ve kontağın açık olduğunu kontrol edin\n"
                f"• ELM327 v1.5+ ve K+DCAN için FTDI sürücüsü gerekir"
            )
            self.transport = None

    def _disconnect_transport(self):
        # Tüm modül sekmelerini kapat
        for tab in list(self.module_tabs.values()):
            tab.disconnect_module()
        if hasattr(self, "_voltage_timer"):
            self._voltage_timer.stop()
        if self.transport:
            try:
                self.transport.disconnect()
            except Exception:
                pass
        self.transport = None
        self._update_connection_state(connected=False)

    def _update_connection_state(self, connected=False):
        if connected:
            self.btn_connect.setText(f"Bağlantıyı Kes ({self.transport_port})")
            self.status_conn.setText("● BAĞLI")
            self.status_conn.setStyleSheet("color: #3ca56a; font-weight: 600;")
            self.status.showMessage(f"Bağlandı: {self.transport_port}", 4000)
        else:
            self.btn_connect.setText("Araca Bağlan")
            self.status_conn.setText("● Bağlı değil")
            self.status_conn.setStyleSheet("color: #d44848; font-weight: 600;")
            self.status_voltage.setText("")

    def _update_voltage(self):
        if isinstance(self.transport, ELM327Transport):
            try:
                v = self.transport.get_voltage()
                self.status_voltage.setText(f"  Akü: {v:.1f} V")
            except Exception:
                pass

    # ---------- Modül açma ----------
    def on_module_open(self, item):
        if item is None:
            return
        if not self.transport:
            QMessageBox.warning(self, "Bağlantı Yok",
                                "Önce 'Araca Bağlan' butonu ile adaptörü bağlayın.")
            return

        key = item.data(Qt.ItemDataRole.UserRole)
        info = self.current_profile["modules"][key]
        short = info["short"]

        # Aynı modül zaten açıksa sekmesine git
        if key in self.module_tabs:
            idx = self.tab_widget.indexOf(self.module_tabs[key])
            self.tab_widget.setCurrentIndex(idx)
            return

        module = Module(info, self.transport)
        tab = ModuleTab(module, parent=self)
        idx = self.tab_widget.addTab(tab, f"  {short}  ")
        self.tab_widget.setCurrentIndex(idx)
        self.module_tabs[key] = tab

        # Otomatik bağlan
        tab.connect_module()

    def on_tab_close(self, index):
        widget = self.tab_widget.widget(index)
        if isinstance(widget, ModuleTab):
            widget.disconnect_module()
            # module_tabs sözlüğünden temizle
            for k, v in list(self.module_tabs.items()):
                if v is widget:
                    del self.module_tabs[k]
                    break
        if self.tab_widget.count() > 1:  # Ana sayfayı kapatma
            self.tab_widget.removeTab(index)

    def closeEvent(self, event):
        self._disconnect_transport()
        event.accept()
