"""
CBS (Condition Based Service) - Servis aralığı okuma/yazma.
E53 IKE/Kombi modülünde saklı yağ servisi, inspection, fren sıvısı vs.
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List
from src.protocol.kwp2000 import KWP2000Error

logger = logging.getLogger(__name__)


# CBS servis türleri (E53 IKE/Kombi)
CBS_SERVICES = {
    0x01: {"ad": "Yağ Servisi", "max_km": 25000, "max_gun": 730},
    0x02: {"ad": "Inspection", "max_km": 50000, "max_gun": 730},
    0x03: {"ad": "Fren Balatası Ön", "max_km": 30000, "max_gun": 730},
    0x04: {"ad": "Fren Balatası Arka", "max_km": 30000, "max_gun": 730},
    0x05: {"ad": "Fren Hidroliği", "max_km": 60000, "max_gun": 730},
    0x06: {"ad": "Mikrofiltre (Polen)", "max_km": 60000, "max_gun": 730},
    0x07: {"ad": "Egzoz Muayene", "max_km": 0, "max_gun": 730},
    0x08: {"ad": "Genel Muayene (TÜV)", "max_km": 0, "max_gun": 730},
}


class CBSManager:
    """E53 CBS yönetimi - okuma ve yazma."""

    def __init__(self, ike_module):
        self.module = ike_module

    def read_all(self) -> List[Dict]:
        """Tüm CBS kayıtlarını oku."""
        result = []
        for svc_id, info in CBS_SERVICES.items():
            try:
                # Servis 0x21, local ID = 0x50 + svc_id formatı (E53 IKE)
                data = self.module.kwp.read_data_by_local_id(0x50 + svc_id)
                # Bayt formatı: [km_kalan_hi, km_kalan_lo, gun_kalan_hi, gun_kalan_lo, durum]
                if len(data) >= 5:
                    km_kalan = (data[1] << 8) | data[2]
                    gun_kalan = ((data[3] << 8) | data[4]) - 32768  # işaretli
                    result.append({
                        "id": svc_id,
                        "ad": info["ad"],
                        "kalan_km": km_kalan * 50,  # 50 km adım
                        "kalan_gun": gun_kalan,
                        "tahmini_tarih": (datetime.now() + timedelta(days=gun_kalan)).strftime("%d.%m.%Y") if gun_kalan > 0 else "Süresi geçti",
                        "ham": data.hex(" "),
                    })
                else:
                    result.append({
                        "id": svc_id,
                        "ad": info["ad"],
                        "kalan_km": None,
                        "kalan_gun": None,
                        "tahmini_tarih": "Okunamadı",
                    })
            except KWP2000Error as e:
                result.append({
                    "id": svc_id,
                    "ad": info["ad"],
                    "kalan_km": None,
                    "kalan_gun": None,
                    "tahmini_tarih": f"Hata: {e}",
                })
        return result

    def reset_service(self, svc_id: int) -> bool:
        """Bir servisi sıfırla (maksimum değere set et)."""
        info = CBS_SERVICES.get(svc_id)
        if not info:
            raise ValueError(f"Bilinmeyen servis: {svc_id}")
        # Rutin 0x07 ile CBS reset (parametre: servis ID)
        self.module.kwp.start_routine(0x07, bytes([svc_id]))
        logger.info("CBS sıfırlandı: %s", info["ad"])
        return True

    def write_service(self, svc_id: int, kalan_km: int, kalan_gun: int) -> bool:
        """
        CBS değerini manuel yaz (özelleştirilmiş aralık).
        Servis 0x3B (WriteDataByLocalID) kullanır.
        """
        info = CBS_SERVICES.get(svc_id)
        if not info:
            raise ValueError(f"Bilinmeyen servis: {svc_id}")

        km_units = kalan_km // 50  # 50 km adım
        gun_signed = kalan_gun + 32768

        data = bytes([
            svc_id,
            (km_units >> 8) & 0xFF, km_units & 0xFF,
            (gun_signed >> 8) & 0xFF, gun_signed & 0xFF,
        ])
        # WriteDataByLocalID (0x3B) servisi
        self.module.kwp._send_raw(0x3B, bytes([0x50 + svc_id]) + data)
        logger.info("CBS yazıldı: %s = %d km / %d gün", info["ad"], kalan_km, kalan_gun)
        return True
