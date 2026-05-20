"""
CBS yönetimi ve rapor dışa aktarma birim testleri.
"""
import unittest
import tempfile
import os
from unittest.mock import MagicMock
from src.modules.cbs_manager import CBSManager, CBS_SERVICES
from src.utils.report_export import (
    export_dtcs_csv, export_live_data_csv, export_cbs_csv
)


class TestCBSManager(unittest.TestCase):
    def setUp(self):
        self.module = MagicMock()
        self.cbs = CBSManager(self.module)

    def test_cbs_services_defined(self):
        self.assertEqual(len(CBS_SERVICES), 8)
        self.assertIn(0x01, CBS_SERVICES)
        self.assertEqual(CBS_SERVICES[0x01]["ad"], "Yağ Servisi")

    def test_reset_service_calls_routine(self):
        self.cbs.reset_service(0x01)
        self.module.kwp.start_routine.assert_called_once_with(0x07, bytes([0x01]))

    def test_reset_unknown_raises(self):
        with self.assertRaises(ValueError):
            self.cbs.reset_service(0xFF)

    def test_write_service_encodes_km(self):
        self.cbs.write_service(0x01, kalan_km=15000, kalan_gun=400)
        # 15000 / 50 = 300 = 0x012C
        # 400 + 32768 = 33168 = 0x8190
        self.module.kwp._send_raw.assert_called_once()
        args = self.module.kwp._send_raw.call_args[0]
        self.assertEqual(args[0], 0x3B)  # WriteDataByLocalID
        payload = args[1]
        # Local ID = 0x50 + 0x01 = 0x51, sonra svc_id + km_hi + km_lo + gun_hi + gun_lo
        self.assertEqual(payload[0], 0x51)
        self.assertEqual(payload[1], 0x01)
        self.assertEqual(payload[2], 0x01)  # 0x012C high
        self.assertEqual(payload[3], 0x2C)  # 0x012C low


class TestReportExport(unittest.TestCase):
    def test_export_dtcs_csv(self):
        dtcs = [
            {"code": "0x2741", "status_byte": "0x60",
             "flags": ["Mevcut arıza"], "aciklama": "VANOS giriş sensörü"},
            {"code": "0x29F1", "status_byte": "0x68",
             "flags": ["Bekleyen arıza"], "aciklama": "Lambda sensörü yavaş"},
        ]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            path = f.name
        try:
            result = export_dtcs_csv("DME", dtcs, path)
            self.assertEqual(result, path)
            with open(path, encoding="utf-8-sig") as f:
                content = f.read()
            self.assertIn("VANOS", content)
            self.assertIn("0x2741", content)
        finally:
            os.unlink(path)

    def test_export_live_data_csv(self):
        snapshots = [
            [{"id": "0x01", "isim": "RPM", "deger": 850, "birim": "d/d"},
             {"id": "0x03", "isim": "Soğutucu", "deger": 88, "birim": "°C"}],
            [{"id": "0x01", "isim": "RPM", "deger": 1200, "birim": "d/d"},
             {"id": "0x03", "isim": "Soğutucu", "deger": 89, "birim": "°C"}],
        ]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            path = f.name
        try:
            result = export_live_data_csv("DME", snapshots, path)
            with open(path, encoding="utf-8-sig") as f:
                lines = f.readlines()
            # Modül + boş + header + 2 satır
            self.assertGreaterEqual(len(lines), 5)
            self.assertIn("RPM", lines[2])
            self.assertIn("850", lines[3])
            self.assertIn("1200", lines[4])
        finally:
            os.unlink(path)

    def test_export_cbs_csv(self):
        records = [
            {"ad": "Yağ Servisi", "kalan_km": 5000, "kalan_gun": 180, "tahmini_tarih": "01.06.2026"},
        ]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            path = f.name
        try:
            export_cbs_csv(records, path)
            with open(path, encoding="utf-8-sig") as f:
                content = f.read()
            self.assertIn("Yağ Servisi", content)
            self.assertIn("5000", content)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
