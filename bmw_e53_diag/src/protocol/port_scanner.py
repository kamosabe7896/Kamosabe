"""
Kullanılabilir COM/Bluetooth bağlantı noktalarını tarama yardımcısı.
"""
import logging
import serial.tools.list_ports

logger = logging.getLogger(__name__)


def list_serial_ports() -> list:
    """Sistemdeki seri portları listele."""
    ports = []
    for p in serial.tools.list_ports.comports():
        info = {
            "device": p.device,
            "description": p.description or "",
            "manufacturer": p.manufacturer or "",
            "hwid": p.hwid or "",
        }
        # FTDI / K+DCAN tahmini
        desc = (info["description"] + " " + info["manufacturer"]).upper()
        if "FTDI" in desc or "FT232" in desc:
            info["kind"] = "K+DCAN (FTDI)"
        elif "BLUETOOTH" in desc or "BT" in desc:
            info["kind"] = "Bluetooth ELM327"
        elif "USB" in desc and ("OBD" in desc or "ELM" in desc):
            info["kind"] = "USB ELM327"
        else:
            info["kind"] = "Seri Port"
        ports.append(info)
    return ports
