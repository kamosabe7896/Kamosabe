"""
Araç profilleri birim testleri.
"""
import unittest
from src.data.vehicles import (
    VEHICLE_PROFILES, get_profile, list_profiles, COMMON_MODULES
)


class TestVehicleProfiles(unittest.TestCase):
    def test_all_profiles_exist(self):
        self.assertIn("E53", VEHICLE_PROFILES)
        self.assertIn("E46", VEHICLE_PROFILES)
        self.assertIn("E39", VEHICLE_PROFILES)
        self.assertIn("E60", VEHICLE_PROFILES)

    def test_each_profile_has_required_fields(self):
        for code, prof in VEHICLE_PROFILES.items():
            self.assertIn("code", prof, f"{code}: code yok")
            self.assertIn("ad", prof, f"{code}: ad yok")
            self.assertIn("yillar", prof, f"{code}: yillar yok")
            self.assertIn("modules", prof, f"{code}: modules yok")
            self.assertGreater(len(prof["modules"]), 5, f"{code}: yetersiz modül")

    def test_all_modules_have_address(self):
        for code, prof in VEHICLE_PROFILES.items():
            for key, mod in prof["modules"].items():
                self.assertIn("address", mod, f"{code}/{key}: address yok")
                self.assertIsInstance(mod["address"], int)
                self.assertIn("short", mod)

    def test_e53_has_vgsg(self):
        e53 = get_profile("E53")
        self.assertIn("vgsg", e53["modules"])

    def test_e46_has_smg(self):
        e46 = get_profile("E46")
        self.assertIn("smg", e46["modules"])

    def test_e60_has_cas_not_ews(self):
        e60 = get_profile("E60")
        self.assertIn("cas", e60["modules"])
        # E60'ta EWS yerine CAS olmalı
        self.assertNotIn("ews", e60["modules"])

    def test_get_profile_case_insensitive(self):
        self.assertEqual(get_profile("e53")["code"], "E53")
        self.assertEqual(get_profile("E53")["code"], "E53")
        self.assertIsNone(get_profile("XYZ"))

    def test_list_profiles_summary(self):
        profs = list_profiles()
        self.assertEqual(len(profs), 4)
        for p in profs:
            self.assertIn("code", p)
            self.assertIn("modul_sayisi", p)
            self.assertGreater(p["modul_sayisi"], 0)


if __name__ == "__main__":
    unittest.main()
