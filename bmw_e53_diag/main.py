"""
Kemosabe X5 — Ana giriş noktası.
BMW E53 (1999-2006) için Türkçe teşhis uygulaması.

Çalıştırma:
    python main.py

Derleme (Windows .exe):
    pyinstaller kemosabe_x5.spec
"""
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon

from src.utils.logger import setup_logger
from src.ui.main_window import MainWindow
from src.ui.styles import QSS


def main():
    logger = setup_logger()
    logger.info("Kemosabe X5 başlatılıyor...")

    # PyQt6 - DPI ölçekleme otomatik (Qt6'da varsayılan)
    app = QApplication(sys.argv)
    app.setApplicationName("Kemosabe X5")
    app.setOrganizationName("Kemosabe")
    app.setStyleSheet(QSS)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
