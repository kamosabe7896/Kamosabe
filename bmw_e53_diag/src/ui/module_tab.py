"""
Modül teşhis sekmesi - DTC, canlı veri, aktif test sekmeleri içerir.
"""
import logging
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QTabWidget, QMessageBox,
    QHeaderView, QTextEdit, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal
from src.modules.base import Module
from src.modules.active_tests import ActiveTests
from src.protocol.kwp2000 import KWP2000Error

logger = logging.getLogger(__name__)


class WorkerThread(QThread):
    """Arka plan iş parçacığı - UI'yi bloklamadan KWP2000 çağrıları."""
    finished_ok = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            result = self.fn(*self.args, **self.kwargs)
            self.finished_ok.emit(result)
        except Exception as e:
            logger.exception("Worker hata:")
            self.failed.emit(str(e))


class ModuleTab(QWidget):
    """Bir modül için tam teşhis arayüzü."""

    def __init__(self, module: Module, parent=None):
        super().__init__(parent)
        self.module = module
        self.live_timer = QTimer(self)
        self.live_timer.timeout.connect(self.refresh_live_data)
        self.tester_timer = QTimer(self)
        self.tester_timer.timeout.connect(self.send_tester_present)
        self._workers = []
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)

        # Üst başlık - modül bilgisi
        header = QHBoxLayout()
        title = QLabel(self.module.name)
        title.setObjectName("section")
        header.addWidget(title)
        header.addStretch(1)
        self.status_label = QLabel("● Bağlı değil")
        self.status_label.setObjectName("status_err")
        header.addWidget(self.status_label)
        layout.addLayout(header)

        addr_label = QLabel(
            f"Adres: 0x{self.module.address:02X}  •  "
            f"Protokol: KWP2000 K-line  •  {self.module.info.get('description', '')}"
        )
        addr_label.setStyleSheet("color: #a3afba;")
        layout.addWidget(addr_label)

        # İç sekmeler: DTC | Canlı Veri | Aktif Testler | ECU Bilgisi
        self.inner_tabs = QTabWidget()
        self.inner_tabs.addTab(self._build_dtc_tab(), "Arıza Kodları")
        self.inner_tabs.addTab(self._build_live_tab(), "Canlı Veri")
        self.inner_tabs.addTab(self._build_test_tab(), "Aktif Testler")
        self.inner_tabs.addTab(self._build_info_tab(), "ECU Bilgisi")
        layout.addWidget(self.inner_tabs, 1)

    # ---------- DTC sekmesi ----------
    def _build_dtc_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)

        btn_row = QHBoxLayout()
        self.btn_read_dtc = QPushButton("Arıza Kodlarını Oku")
        self.btn_read_dtc.setObjectName("primary")
        self.btn_read_dtc.clicked.connect(self.read_dtcs)
        btn_row.addWidget(self.btn_read_dtc)

        self.btn_clear_dtc = QPushButton("Tüm Kodları Sil")
        self.btn_clear_dtc.setObjectName("danger")
        self.btn_clear_dtc.clicked.connect(self.clear_dtcs)
        btn_row.addWidget(self.btn_clear_dtc)
        btn_row.addStretch(1)
        v.addLayout(btn_row)

        self.dtc_table = QTableWidget(0, 4)
        self.dtc_table.setHorizontalHeaderLabels(["Kod", "Statü", "Durum", "Açıklama"])
        self.dtc_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.dtc_table.setAlternatingRowColors(True)
        v.addWidget(self.dtc_table, 1)

        self.dtc_status = QLabel("Henüz okuma yapılmadı")
        self.dtc_status.setStyleSheet("color: #a3afba;")
        v.addWidget(self.dtc_status)
        return w

    def read_dtcs(self):
        if not self.module._connected:
            QMessageBox.warning(self, "Hata", "Önce modüle bağlanın")
            return
        self.dtc_status.setText("Okunuyor...")
        self.btn_read_dtc.setEnabled(False)
        self._run_worker(self.module.read_dtcs, self._on_dtcs_read, self._on_error)

    def _on_dtcs_read(self, dtcs):
        self.btn_read_dtc.setEnabled(True)
        self.dtc_table.setRowCount(0)
        if not dtcs:
            self.dtc_status.setText("✓ Arıza kodu bulunamadı")
            self.dtc_status.setStyleSheet("color: #3ca56a;")
            return
        for d in dtcs:
            row = self.dtc_table.rowCount()
            self.dtc_table.insertRow(row)
            self.dtc_table.setItem(row, 0, QTableWidgetItem(d["code"]))
            self.dtc_table.setItem(row, 1, QTableWidgetItem(d["status_byte"]))
            self.dtc_table.setItem(row, 2, QTableWidgetItem(", ".join(d["flags"])))
            self.dtc_table.setItem(row, 3, QTableWidgetItem(d["aciklama"]))
        self.dtc_table.resizeColumnsToContents()
        self.dtc_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.dtc_status.setText(f"⚠ {len(dtcs)} arıza kodu bulundu")
        self.dtc_status.setStyleSheet("color: #e0a420;")

    def clear_dtcs(self):
        if not self.module._connected:
            return
        reply = QMessageBox.question(
            self, "Onay",
            f"{self.module.short} modülündeki TÜM arıza kodları silinecek. Devam?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        self.btn_clear_dtc.setEnabled(False)
        self._run_worker(self.module.clear_dtcs, self._on_dtcs_cleared, self._on_error)

    def _on_dtcs_cleared(self, _):
        self.btn_clear_dtc.setEnabled(True)
        self.dtc_table.setRowCount(0)
        self.dtc_status.setText("✓ Tüm kodlar silindi")
        self.dtc_status.setStyleSheet("color: #3ca56a;")

    # ---------- Canlı veri sekmesi ----------
    def _build_live_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)

        btn_row = QHBoxLayout()
        self.btn_live_start = QPushButton("Canlı Veriyi Başlat")
        self.btn_live_start.setObjectName("primary")
        self.btn_live_start.clicked.connect(self.toggle_live)
        btn_row.addWidget(self.btn_live_start)
        btn_row.addStretch(1)
        self.live_rate_label = QLabel("0 Hz")
        self.live_rate_label.setStyleSheet("color: #a3afba;")
        btn_row.addWidget(self.live_rate_label)
        v.addLayout(btn_row)

        self.live_table = QTableWidget(0, 3)
        self.live_table.setHorizontalHeaderLabels(["Parametre", "Değer", "Birim"])
        self.live_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.live_table.setAlternatingRowColors(True)
        v.addWidget(self.live_table, 1)
        return w

    def toggle_live(self):
        if self.live_timer.isActive():
            self.live_timer.stop()
            self.btn_live_start.setText("Canlı Veriyi Başlat")
            self.live_rate_label.setText("0 Hz")
        else:
            if not self.module._connected:
                QMessageBox.warning(self, "Hata", "Önce modüle bağlanın")
                return
            self.live_timer.start(500)  # 2 Hz - K-line için makul
            self.btn_live_start.setText("Durdur")
            self.live_rate_label.setText("2 Hz")

    def refresh_live_data(self):
        if any(w.isRunning() for w in self._workers):
            return
        self._run_worker(self.module.read_live_data, self._on_live_data, self._on_live_err)

    def _on_live_data(self, data):
        self.live_table.setRowCount(len(data))
        for i, d in enumerate(data):
            self.live_table.setItem(i, 0, QTableWidgetItem(d["isim"]))
            val = d.get("deger")
            if val is None:
                self.live_table.setItem(i, 1, QTableWidgetItem("—"))
            else:
                self.live_table.setItem(i, 1, QTableWidgetItem(str(val)))
            self.live_table.setItem(i, 2, QTableWidgetItem(d["birim"]))

    def _on_live_err(self, err):
        # Sessizce devam - bazı PID'ler desteklenmeyebilir
        logger.debug("Canlı veri hatası: %s", err)

    # ---------- Aktif testler sekmesi ----------
    def _build_test_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)

        tests = ActiveTests.get_available_tests(self.module.short)
        if not tests:
            lbl = QLabel("Bu modül için tanımlı aktif test yok.")
            lbl.setStyleSheet("color: #a3afba; padding: 20px;")
            v.addWidget(lbl)
            v.addStretch(1)
            return w

        self.test_list = QListWidget()
        for t in tests:
            item = QListWidgetItem(f"  ▸  {t['ad']}")
            item.setData(Qt.ItemDataRole.UserRole, t)
            self.test_list.addItem(item)
        self.test_list.itemSelectionChanged.connect(self._on_test_select)
        v.addWidget(self.test_list, 2)

        self.test_info = QTextEdit()
        self.test_info.setReadOnly(True)
        self.test_info.setMaximumHeight(120)
        v.addWidget(self.test_info)

        self.btn_run_test = QPushButton("Testi Çalıştır")
        self.btn_run_test.setObjectName("primary")
        self.btn_run_test.setEnabled(False)
        self.btn_run_test.clicked.connect(self.run_active_test)
        v.addWidget(self.btn_run_test)

        return w

    def _on_test_select(self):
        items = self.test_list.selectedItems()
        if not items:
            return
        t = items[0].data(Qt.ItemDataRole.UserRole)
        self.test_info.setPlainText(
            f"AÇIKLAMA:\n{t['aciklama']}\n\n⚠ UYARI:\n{t['uyari']}"
        )
        self.btn_run_test.setEnabled(True)

    def run_active_test(self):
        items = self.test_list.selectedItems()
        if not items:
            return
        t = items[0].data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(
            self, "Onay",
            f"'{t['ad']}' testi çalıştırılacak.\n\n{t['uyari']}\n\nDevam?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        self.btn_run_test.setEnabled(False)
        self._run_worker(
            lambda: ActiveTests.run_test(self.module, t["id"]),
            self._on_test_done, self._on_error
        )

    def _on_test_done(self, result):
        self.btn_run_test.setEnabled(True)
        if result.get("basari"):
            QMessageBox.information(self, "Test Sonucu", result["mesaj"])
        else:
            QMessageBox.warning(self, "Test Başarısız", result["mesaj"])

    # ---------- ECU bilgi sekmesi ----------
    def _build_info_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        self.btn_read_info = QPushButton("ECU Bilgisini Oku")
        self.btn_read_info.setObjectName("primary")
        self.btn_read_info.clicked.connect(self.read_info)
        v.addWidget(self.btn_read_info, alignment=Qt.AlignmentFlag.AlignLeft)
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        v.addWidget(self.info_text, 1)
        return w

    def read_info(self):
        if not self.module._connected:
            QMessageBox.warning(self, "Hata", "Önce modüle bağlanın")
            return
        self.btn_read_info.setEnabled(False)
        self._run_worker(self.module.read_identification, self._on_info_read, self._on_error)

    def _on_info_read(self, info):
        self.btn_read_info.setEnabled(True)
        text = ""
        for k, v in info.items():
            text += f"{k.upper():>20}: {v}\n"
        self.info_text.setPlainText(text or "Bilgi okunamadı")

    # ---------- Bağlantı yönetimi ----------
    def connect_module(self):
        self.status_label.setText("● Bağlanılıyor...")
        self.status_label.setObjectName("status_err")
        self.style().unpolish(self.status_label)
        self.style().polish(self.status_label)
        self._run_worker(self.module.connect, self._on_connected, self._on_error)

    def _on_connected(self, ok):
        if ok:
            self.status_label.setText("● Bağlı")
            self.status_label.setObjectName("status_ok")
            self.tester_timer.start(2000)
        else:
            self.status_label.setText("● Bağlanamadı")
            self.status_label.setObjectName("status_err")
        self.style().unpolish(self.status_label)
        self.style().polish(self.status_label)

    def disconnect_module(self):
        self.tester_timer.stop()
        self.live_timer.stop()
        self.module.disconnect()
        self.status_label.setText("● Bağlı değil")
        self.status_label.setObjectName("status_err")

    def send_tester_present(self):
        if self.module._connected and not any(w.isRunning() for w in self._workers):
            try:
                self.module.tester_present()
            except Exception:
                pass

    # ---------- Yardımcılar ----------
    def _run_worker(self, fn, on_ok, on_err):
        w = WorkerThread(fn)
        w.finished_ok.connect(on_ok)
        w.failed.connect(on_err)
        w.finished.connect(lambda: self._workers.remove(w) if w in self._workers else None)
        self._workers.append(w)
        w.start()

    def _on_error(self, msg):
        logger.error("İşlem hatası: %s", msg)
        QMessageBox.warning(self, "İşlem Başarısız", msg)
        # Bağlantıyı düşür
        if isinstance(msg, str) and ("bağlantı" in msg.lower() or "yanıt yok" in msg.lower()):
            self.disconnect_module()
