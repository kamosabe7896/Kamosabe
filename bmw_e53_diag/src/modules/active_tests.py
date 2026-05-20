"""
E53'e özel aktif testler ve adaptasyon rutinleri.
"""
import logging
from typing import Dict, Any
from src.protocol.kwp2000 import KWP2000Error
from src.modules.base import Module

logger = logging.getLogger(__name__)


class ActiveTests:
    """Modüle özel aktif test ve rutinler."""

    # Rutin ID'leri (BMW EDIABAS dokümantasyonundan)
    ROUTINE_DME_ADAPT_RESET = 0x03
    ROUTINE_DME_DISA_TEST = 0x0A
    ROUTINE_DME_VANOS_TEST = 0x0B
    ROUTINE_DME_FAN_TEST = 0x10
    ROUTINE_DME_EWP_TEST = 0x11
    ROUTINE_DME_SAP_TEST = 0x0C  # İkincil hava pompası
    ROUTINE_EGS_ADAPT_RESET = 0x05
    ROUTINE_DSC_PRECHARGE_PUMP = 0x20
    ROUTINE_IKE_SERVICE_RESET = 0x07

    @staticmethod
    def get_available_tests(module_short: str) -> list:
        """Modüle göre uygun testleri döndür."""
        tests = {
            "DME": [
                {"id": "adapt_reset", "ad": "Adaptasyon değerlerini sıfırla",
                 "aciklama": "MAF, lambda, rölanti adaptasyonlarını sıfırlar",
                 "uyari": "Sıfırlama sonrası 5-10 dk rölantide bırakın"},
                {"id": "disa_test", "ad": "DISA klape testi",
                 "aciklama": "Emme manifoldu klapesini aç/kapa testi",
                 "uyari": "Motor çalışmazken yapın"},
                {"id": "vanos_test", "ad": "VANOS solenoid testi",
                 "aciklama": "Giriş ve çıkış VANOS solenoidlerini test eder",
                 "uyari": "Motor çalışırken yapın"},
                {"id": "fan_test", "ad": "Soğutma fanı testi",
                 "aciklama": "Elektrikli soğutma fanını çalıştırır",
                 "uyari": "Kontak açık olmalı"},
                {"id": "ewp_test", "ad": "Elektrikli su pompası (EWP) testi",
                 "aciklama": "Auxiliary su pompasını çalıştırır",
                 "uyari": "Sadece N62 motorlarında"},
                {"id": "sap_test", "ad": "İkincil hava pompası (SAP) testi",
                 "aciklama": "Soğuk start hava pompasını test eder",
                 "uyari": "Motor soğukken anlamlı"},
            ],
            "EGS": [
                {"id": "adapt_reset", "ad": "Şanzıman adaptasyonu sıfırla",
                 "aciklama": "Vites geçiş öğrenme değerlerini sıfırlar (5HP19/24/6HP26)",
                 "uyari": "Sıfırlama sonrası 50+ km öğrenme sürüşü gerekir"},
            ],
            "DSC": [
                {"id": "precharge_test", "ad": "Pre-charge pompa testi",
                 "aciklama": "DSC pre-charge pompasını çalıştırır",
                 "uyari": "Fren pedalına basmayın"},
            ],
            "IKE": [
                {"id": "service_reset", "ad": "Servis (CBS) sıfırlama",
                 "aciklama": "Yağ servisi / inspection aralığını sıfırlar",
                 "uyari": "Servis yapıldıktan sonra kullanın"},
            ],
        }
        return tests.get(module_short, [])

    @staticmethod
    def run_test(module: Module, test_id: str, params: dict = None) -> Dict[str, Any]:
        """Aktif testi çalıştır."""
        params = params or {}
        try:
            if module.short == "DME":
                if test_id == "adapt_reset":
                    module.kwp.start_routine(ActiveTests.ROUTINE_DME_ADAPT_RESET)
                    return {"basari": True, "mesaj": "Motor adaptasyonu sıfırlandı. Aracı çalıştırın ve 10 dk rölantide bırakın."}
                elif test_id == "disa_test":
                    module.kwp.start_routine(ActiveTests.ROUTINE_DME_DISA_TEST)
                    return {"basari": True, "mesaj": "DISA klape testi başladı. Manifolddan ses dinleyin."}
                elif test_id == "vanos_test":
                    module.kwp.start_routine(ActiveTests.ROUTINE_DME_VANOS_TEST)
                    return {"basari": True, "mesaj": "VANOS testi başladı. RPM değişimi gözlemleyin."}
                elif test_id == "fan_test":
                    module.kwp.start_routine(ActiveTests.ROUTINE_DME_FAN_TEST, bytes([0xFF]))
                    return {"basari": True, "mesaj": "Soğutma fanı tam güçte çalıştırıldı."}
                elif test_id == "ewp_test":
                    module.kwp.start_routine(ActiveTests.ROUTINE_DME_EWP_TEST, bytes([0xFF]))
                    return {"basari": True, "mesaj": "Elektrikli su pompası çalıştırıldı."}
                elif test_id == "sap_test":
                    module.kwp.start_routine(ActiveTests.ROUTINE_DME_SAP_TEST)
                    return {"basari": True, "mesaj": "İkincil hava pompası 30 sn çalışacak."}
            elif module.short == "EGS" and test_id == "adapt_reset":
                module.kwp.start_routine(ActiveTests.ROUTINE_EGS_ADAPT_RESET)
                return {
                    "basari": True,
                    "mesaj": "Şanzıman adaptasyonu sıfırlandı. 50+ km karışık sürüş "
                            "yaparak yeniden öğrenme yapın (kademeli olarak iyileşir)."
                }
            elif module.short == "DSC" and test_id == "precharge_test":
                module.kwp.start_routine(ActiveTests.ROUTINE_DSC_PRECHARGE_PUMP, bytes([0x01]))
                return {"basari": True, "mesaj": "Pre-charge pompası 5 sn çalışacak. Sesi dinleyin."}
            elif module.short == "IKE" and test_id == "service_reset":
                # CBS reset için özel sıra
                module.kwp.start_routine(ActiveTests.ROUTINE_IKE_SERVICE_RESET,
                                         bytes([params.get("type", 0x01)]))
                return {"basari": True, "mesaj": "Servis aralığı sıfırlandı."}
            return {"basari": False, "mesaj": f"Bilinmeyen test: {test_id}"}
        except KWP2000Error as e:
            return {"basari": False, "mesaj": f"Test başarısız: {e}"}
