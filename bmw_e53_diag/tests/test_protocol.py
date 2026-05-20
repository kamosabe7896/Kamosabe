"""
KWP2000 protokol birim testleri - donanım gerektirmez.
"""
import unittest
from unittest.mock import MagicMock
from src.protocol.kwp2000 import KWP2000, KWP2000Error, NegativeResponseError


class TestKWP2000(unittest.TestCase):
    def setUp(self):
        self.transport = MagicMock()
        self.kwp = KWP2000(self.transport, ecu_address=0x12)

    def test_checksum_basic(self):
        data = bytes([0x81, 0x12, 0xF1, 0x10, 0x81])
        self.assertEqual(self.kwp._calc_checksum(data), sum(data) & 0xFF)

    def test_build_header(self):
        h = self.kwp._build_header(payload_len=2)
        self.assertEqual(h[0], 0x82)  # 0x80 | 2
        self.assertEqual(h[1], 0x12)  # ECU
        self.assertEqual(h[2], 0xF1)  # Tester

    def test_positive_response_parse(self):
        # [fmt(0x82), dest, src, svc+0x40, data, checksum]
        raw = bytes([0x82, 0xF1, 0x12, 0x50, 0x81, 0x00])
        payload = self.kwp._parse_response(raw, expected_service=0x10)
        self.assertEqual(payload, bytes([0x81]))

    def test_negative_response_raises(self):
        # 0x7F + service + NRC
        raw = bytes([0x83, 0xF1, 0x12, 0x7F, 0x10, 0x33, 0x00])
        with self.assertRaises(NegativeResponseError) as cm:
            self.kwp._parse_response(raw, expected_service=0x10)
        self.assertEqual(cm.exception.nrc, 0x33)

    def test_read_dtcs_parses_count(self):
        # 2 DTC: 0x29F1 (status 0x68), 0x2741 (status 0x60)
        # KWP cevap payload: count + (code_hi, code_lo, status) * count
        # Yanıt: [fmt, dest, src, svc+0x40, count=2, ...3 bayt, ...3 bayt, checksum]
        resp = bytes([
            0x88, 0xF1, 0x12, 0x58,
            0x02,
            0x29, 0xF1, 0x68,
            0x27, 0x41, 0x60,
            0x00,
        ])
        self.transport.send_frame.return_value = resp
        dtcs = self.kwp.read_dtcs()
        self.assertEqual(len(dtcs), 2)
        self.assertEqual(dtcs[0], (0x29F1, 0x68))
        self.assertEqual(dtcs[1], (0x2741, 0x60))


class TestDTCDatabase(unittest.TestCase):
    def test_lookup_known_dtc(self):
        from src.data.dtc_database import lookup_dtc
        desc = lookup_dtc("DME", 0x2741)
        self.assertIn("VANOS", desc)

    def test_lookup_unknown_dtc(self):
        from src.data.dtc_database import lookup_dtc
        desc = lookup_dtc("DME", 0x9999)
        self.assertIn("Bilinmeyen", desc)

    def test_format_dtc_status(self):
        from src.data.dtc_database import format_dtc
        f = format_dtc(0x2741, 0xC0)  # 0x80 + 0x40 = lamba + mevcut
        self.assertIn("Uyarı lambası YANIK", f["flags"])
        self.assertIn("Mevcut arıza", f["flags"])


class TestE53Modules(unittest.TestCase):
    def test_all_modules_have_required_fields(self):
        from src.data.e53_modules import E53_MODULES
        for key, info in E53_MODULES.items():
            self.assertIn("name", info, f"{key}: name yok")
            self.assertIn("short", info, f"{key}: short yok")
            self.assertIn("address", info, f"{key}: address yok")
            self.assertIsInstance(info["address"], int)
            self.assertTrue(0 <= info["address"] <= 0xFF)


class TestPIDDatabase(unittest.TestCase):
    def test_dme_rpm_calculation(self):
        from src.data.pid_database import DME_LIVE_DATA
        rpm_spec = DME_LIVE_DATA[0x01]
        # 0x0A 0x00 = 2560 * 0.5 = 1280 rpm
        rpm = rpm_spec["formula"](bytes([0x0A, 0x00]))
        self.assertEqual(rpm, 1280.0)

    def test_dme_coolant_temp(self):
        from src.data.pid_database import DME_LIVE_DATA
        spec = DME_LIVE_DATA[0x03]
        # 0x80 = 128 * 0.75 - 48 = 48°C
        temp = spec["formula"](bytes([0x80]))
        self.assertEqual(temp, 48.0)


if __name__ == "__main__":
    unittest.main()
