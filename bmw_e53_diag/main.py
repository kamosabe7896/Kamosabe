"""
Kemosabe X5 — Ana giriş noktası.
BMW E-Serisi (E53, E46, E39, E60) için Türkçe teşhis uygulaması.

Çalıştırma:
    python main.py

Derleme (Windows .exe):
    pyinstaller kemosabe_x5.spec
"""
import sys
from PyQt6.QtWidgets import QApplication

from src.utils.logger import setup_logger
from src.ui.main_window import MainWindow
from src.ui.vehicle_select import VehicleSelectDialog
from src.ui.styles import QSS


def main():
    logger = setup_logger()
    logger.info("Kemosabe X5 başlatılıyor...")

    app = QApplication(sys.argv)
    app.setApplicationName("Kemosabe X5")
    app.setOrganizationName("Kemosabe")
    app.setStyleSheet(QSS)

    # Başlangıçta araç seçimi
    select_dlg = VehicleSelectDialog()
    if select_dlg.exec() != VehicleSelectDialog.DialogCode.Accepted or not select_dlg.selected_code:
        logger.info("Araç seçilmedi, çıkılıyor.")
        sys.exit(0)

    window = MainWindow(initial_vehicle_code=select_dlg.selected_code)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
