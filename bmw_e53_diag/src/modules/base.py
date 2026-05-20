"""
BMW E53 modül üst sınıfı - tüm ECU'lar bunu kullanır.
"""
import logging
from typing import List, Tuple, Dict, Any
from src.protocol.kwp2000 import KWP2000, KWP2000Error
from src.data.dtc_database import lookup_dtc, format_dtc
from src.data.pid_database import LIVE_DATA_TABLES

logger = logging.getLogger(__name__)


class Module:
    """E53 modül soyutlaması."""

    def __init__(self, module_info: dict, transport):
        self.info = module_info
        self.transport = transport
        self.address = module_info["address"]
        self.short = module_info["short"]
        self.name = module_info["name"]
        self.kwp = KWP2000(transport, self.address)
        self._connected = False

    def connect(self) -> bool:
        """Modüle bağlan ve teşhis oturumu başlat."""
        try:
            self.kwp.start_session(KWP2000.SESSION_EXTENDED)
            self._connected = True
            logger.info("%s modülüne bağlandı", self.short)
            return True
        except KWP2000Error as e:
            logger.error("%s bağlantı hatası: %s", self.short, e)
            self._connected = False
            return False

    def disconnect(self) -> None:
        if self._connected:
            self.kwp.stop_session()
            self._connected = False

    def read_identification(self) -> Dict[str, str]:
        """ECU kimliğini oku."""
        result = {}
        try:
            data = self.kwp.read_ecu_identification(0x9B)
            result["ham"] = data.hex(" ")
            # İlk 7 bayt genelde parça numarasıdır
            if len(data) >= 7:
                try:
                    result["parca_no"] = data[:7].decode("ascii", errors="ignore").strip()
                except Exception:
                    pass
            if len(data) >= 17:
                try:
                    result["donanim"] = data[7:14].decode("ascii", errors="ignore").strip()
                    result["uretim_tarihi"] = data[14:20].hex()
                except Exception:
                    pass
        except KWP2000Error as e:
            result["hata"] = str(e)
        return result

    def read_dtcs(self) -> List[Dict[str, Any]]:
        """Aktif/saklı arıza kodlarını oku ve Türkçe açıklamalarla döndür."""
        dtcs = self.kwp.read_dtcs(status_filter=0x00)
        result = []
        for code, status in dtcs:
            entry = format_dtc(code, status)
            entry["aciklama"] = lookup_dtc(self.short, code)
            entry["modul"] = self.short
            result.append(entry)
        return result

    def clear_dtcs(self) -> bool:
        """Tüm DTC'leri sil."""
        return self.kwp.clear_dtcs(0xFF00)

    def read_live_data(self, local_ids: List[int] = None) -> List[Dict[str, Any]]:
        """Canlı veri oku - bu modülün desteklediği PID'leri."""
        table = LIVE_DATA_TABLES.get(self.short, {})
        if local_ids is None:
            local_ids = list(table.keys())

        result = []
        for lid in local_ids:
            spec = table.get(lid)
            if not spec:
                continue
            try:
                raw = self.kwp.read_data_by_local_id(lid)
                # İlk bayt local_id'nin echo'su olabilir
                data = raw[1:] if len(raw) > spec["bytes"] else raw
                if len(data) < spec["bytes"]:
                    raise ValueError("Yetersiz bayt")
                value = spec["formula"](data[:spec["bytes"]])
                result.append({
                    "id": f"0x{lid:02X}",
                    "isim": spec["name"],
                    "deger": round(value, 2) if isinstance(value, float) else value,
                    "birim": spec["unit"],
                    "ham": data[:spec["bytes"]].hex(" "),
                })
            except (KWP2000Error, ValueError, IndexError) as e:
                result.append({
                    "id": f"0x{lid:02X}",
                    "isim": spec["name"],
                    "deger": None,
                    "birim": spec["unit"],
                    "hata": str(e),
                })
        return result

    def tester_present(self) -> None:
        """Oturumu canlı tut."""
        self.kwp.tester_present()
