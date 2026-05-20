"""
BMW E53 DTC (Diagnostic Trouble Code) veritabanı - Türkçe açıklamalarla.
DME, EGS, DSC, SRS, IKE, LCM, GM, EWS modülleri için yaygın arıza kodları.
"""

DTC_DATABASE = {
    # ============ DME (Motor) - M54 / M62 / N62 ============
    "DME": {
        0x2741: "VANOS - Giriş eksantrik konum sensörü hatalı",
        0x2742: "VANOS - Çıkış eksantrik konum sensörü hatalı",
        0x2743: "VANOS - Giriş ayarı limit dışı",
        0x2744: "VANOS - Çıkış ayarı limit dışı",
        0x2A82: "VANOS - Mekanik arıza (solenoid veya ünite)",
        0x2A87: "VANOS - Solenoid sürücü hatası",
        0x2C57: "DISA - Emme manifoldu klape arızası",
        0x2C58: "DISA - Klape pozisyon sensörü",
        0x2745: "Kam mili pozisyon sensörü A",
        0x2747: "Kam mili pozisyon sensörü B",
        0x2746: "Krank mili pozisyon sensörü",
        0x2A7C: "Hava kütle sensörü (MAF) sinyal düşük",
        0x2A7D: "Hava kütle sensörü (MAF) sinyal yüksek",
        0x2A98: "Soğutucu sıvı sıcaklık sensörü hatası",
        0x29D8: "Termostat - soğutma sıvısı sıcaklığı düşük",
        0x29DC: "Termostat - elektrikli termostat sürücü hatası",
        0x29CD: "Yağ seviye sensörü",
        0x29CE: "Yağ sıcaklık sensörü",
        0x29F1: "Lambda sensörü 1 (sensör 1, sıra 1) hızlı yanıt vermiyor",
        0x29F2: "Lambda sensörü 1 (sensör 1, sıra 2) hızlı yanıt vermiyor",
        0x29F3: "Lambda sensörü 2 (sensör 2, sıra 1) yavaş",
        0x29F4: "Lambda sensörü 2 (sensör 2, sıra 2) yavaş",
        0x29FA: "Lambda sondası ısıtıcı sıra 1 sensör 1",
        0x29FB: "Lambda sondası ısıtıcı sıra 2 sensör 1",
        0x2B5A: "İkincil hava pompası - akış yetersiz",
        0x2B5B: "İkincil hava pompası - elektrik arızası",
        0x2B5F: "İkincil hava pompası rölesi",
        0x2C46: "Katalizör verimi - sıra 1 düşük",
        0x2C47: "Katalizör verimi - sıra 2 düşük",
        0x2C32: "Buhar emisyon sistemi (EVAP) sızıntı",
        0x2C33: "EVAP solenoid valfi",
        0x29E0: "Ateşleme bobini 1 - elektrik arızası",
        0x29E1: "Ateşleme bobini 2 - elektrik arızası",
        0x29E2: "Ateşleme bobini 3 - elektrik arızası",
        0x29E3: "Ateşleme bobini 4 - elektrik arızası",
        0x29E4: "Ateşleme bobini 5 - elektrik arızası",
        0x29E5: "Ateşleme bobini 6 - elektrik arızası",
        0x2762: "Silindir 1 - tekleme algılandı",
        0x2763: "Silindir 2 - tekleme algılandı",
        0x2764: "Silindir 3 - tekleme algılandı",
        0x2765: "Silindir 4 - tekleme algılandı",
        0x2766: "Silindir 5 - tekleme algılandı",
        0x2767: "Silindir 6 - tekleme algılandı",
        0x2A19: "Vuruntu sensörü 1",
        0x2A1A: "Vuruntu sensörü 2",
        0x2DC0: "Pedal pozisyon sensörü (PWG) - sinyal 1",
        0x2DC1: "Pedal pozisyon sensörü (PWG) - sinyal 2",
        0x2E7C: "Gaz kelebeği - DMTL sızıntı",
        0x2DB9: "Elektrikli su pompası (EWP) - arıza",
    },

    # ============ EGS (Şanzıman) - 5HP19 / 5HP24 / 6HP26 ============
    "EGS": {
        0x59: "Vites kademesi - mekanik sorun",
        0x5A: "Şanzıman kayma algılandı",
        0x5B: "Kavrama N91 - aşınma limiti",
        0x5C: "Kavrama N92 - aşınma limiti",
        0x5D: "Tork konvertör kavraması (TCC) - kayma",
        0x5E: "EDS-1 basınç regülatörü solenoidi",
        0x5F: "EDS-2 basınç regülatörü solenoidi",
        0x60: "EDS-3 basınç regülatörü solenoidi",
        0x61: "EDS-4 basınç regülatörü solenoidi",
        0x62: "EDS-5 basınç regülatörü solenoidi (TCC kontrol)",
        0x63: "MV-1 vites valfi solenoidi",
        0x64: "MV-2 vites valfi solenoidi",
        0x65: "MV-3 vites valfi solenoidi",
        0x71: "Şanzıman yağ sıcaklık sensörü",
        0x72: "Türbin devir sensörü",
        0x73: "Çıkış devir sensörü",
        0x74: "Vites seçici (gear selector) konum sensörü",
        0x75: "CAN haberleşme - DME ile iletişim kaybı",
        0x76: "Adaptasyon değerleri sınır dışı",
        0x77: "Çalıştırma kilidi (Park/Neutral) sinyali",
        0x78: "Kickdown anahtarı",
        0x82: "EGS iç hata - EEPROM",
        0x83: "EGS iç hata - RAM",
    },

    # ============ DSC (ABS/ESP) - Bosch 5.7 ============
    "DSC": {
        0x5E20: "Ön sol tekerlek hız sensörü",
        0x5E21: "Ön sağ tekerlek hız sensörü",
        0x5E22: "Arka sol tekerlek hız sensörü",
        0x5E23: "Arka sağ tekerlek hız sensörü",
        0x5E30: "Yawrate (savrulma) sensörü - sinyal hatası",
        0x5E31: "Enine ivme sensörü",
        0x5E32: "Direksiyon açı sensörü kalibre değil",
        0x5E40: "Pre-charge pompa motoru",
        0x5E41: "Pre-charge pompa rölesi",
        0x5E50: "Hidrolik blok - solenoid hatası",
        0x5E51: "Fren ışığı anahtarı sinyali",
        0x5E60: "Akü voltajı düşük",
        0x5E61: "Akü voltajı yüksek",
        0x5E70: "CAN - motor (DME) ile iletişim",
        0x5E71: "CAN - şanzıman (EGS) ile iletişim",
        0x5EA0: "El freni anahtarı sinyali",
    },

    # ============ SRS (Airbag) - MRS3/MRS4 ============
    "SRS": {
        0xA001: "Sürücü hava yastığı - elektrik arızası",
        0xA002: "Yolcu hava yastığı - elektrik arızası",
        0xA003: "Sürücü yan hava yastığı (head)",
        0xA004: "Yolcu yan hava yastığı (head)",
        0xA005: "Sürücü yan hava yastığı (thorax)",
        0xA006: "Yolcu yan hava yastığı (thorax)",
        0xA010: "Sürücü emniyet kemeri gergi (BTG)",
        0xA011: "Yolcu emniyet kemeri gergi (BTG)",
        0xA020: "Ön darbe sensörü - sol",
        0xA021: "Ön darbe sensörü - sağ",
        0xA022: "Yan darbe sensörü - sol",
        0xA023: "Yan darbe sensörü - sağ",
        0xA030: "Yolcu koltuğu işgal sensörü (OC)",
        0xA040: "Tokalama sensörü - sürücü",
        0xA041: "Tokalama sensörü - yolcu",
        0xA0F0: "MRS iç hata - EEPROM",
        0xA0F1: "Crash sinyal saklı (sızdırma yapıldı, modül değiştir)",
    },

    # ============ IKE (Gösterge) ============
    "IKE": {
        0x9301: "Yakıt seviye sensörü - sol",
        0x9302: "Yakıt seviye sensörü - sağ",
        0x9310: "Soğutucu sıcaklık göstergesi - sinyal",
        0x9320: "Servis aralığı (CBS) verisi geçersiz",
        0x9330: "Hız sinyali - CAN'dan alınamıyor",
        0x9340: "Dış sıcaklık sensörü",
    },

    # ============ LCM (Işık Modülü) ============
    "LCM": {
        0xC101: "Kısa far sol - arıza",
        0xC102: "Kısa far sağ - arıza",
        0xC103: "Uzun far sol",
        0xC104: "Uzun far sağ",
        0xC105: "Park lambası sol",
        0xC106: "Park lambası sağ",
        0xC107: "Sinyal lambası ön sol",
        0xC108: "Sinyal lambası ön sağ",
        0xC109: "Sinyal lambası arka sol",
        0xC10A: "Sinyal lambası arka sağ",
        0xC110: "Stop lambası sol",
        0xC111: "Stop lambası sağ",
        0xC112: "Üçüncü stop lambası",
        0xC113: "Geri vites lambası",
        0xC114: "Plaka lambası",
        0xC120: "Xenon ateşleyici sol",
        0xC121: "Xenon ateşleyici sağ",
        0xC130: "Otomatik seviyeleme servosu - ön",
        0xC131: "Otomatik seviyeleme servosu - arka",
    },

    # ============ GM (Genel Modül) - ZKE ============
    "GM": {
        0xB001: "Merkezi kilit motoru - sürücü kapısı",
        0xB002: "Merkezi kilit motoru - yolcu kapısı",
        0xB003: "Merkezi kilit motoru - arka sol",
        0xB004: "Merkezi kilit motoru - arka sağ",
        0xB005: "Bagaj kilidi motoru",
        0xB010: "Cam motoru - sürücü",
        0xB011: "Cam motoru - yolcu",
        0xB012: "Cam motoru - arka sol",
        0xB013: "Cam motoru - arka sağ",
        0xB020: "Sunroof motoru",
        0xB030: "Alarm sireni",
        0xB031: "Tilt sensörü",
        0xB032: "Ultrasonik iç sensör",
    },

    # ============ EWS (İmmobilizer) ============
    "EWS": {
        0xE001: "Anahtar transponder okunamadı",
        0xE002: "Anahtar tanınmadı",
        0xE003: "ISN (Individual Serial Number) uyuşmazlığı - DME ile",
        0xE004: "Anten sargısı (immobilizer ring) arızası",
        0xE005: "EEPROM hatası",
        0xE006: "İletişim - DME ile",
        0xE007: "İletişim - kombi (IKE) ile",
    },

    # ============ VGSG (Transfer Kutusu) ============
    "VGSG": {
        0x6F01: "Servo motor - geri besleme sinyali",
        0x6F02: "Servo motor - sürücü H-bridge",
        0x6F03: "Aktarma kavrama - kayma",
        0x6F04: "CAN - DSC ile iletişim",
        0x6F05: "Akü voltajı düşük",
        0x6F0A: "Sıfır pozisyon (referans) bulunamadı",
    },
}


def lookup_dtc(module_short: str, dtc_code: int) -> str:
    """Modüle göre DTC açıklamasını döndür. Bulunamazsa generic mesaj."""
    table = DTC_DATABASE.get(module_short, {})
    desc = table.get(dtc_code)
    if desc:
        return desc
    return f"Bilinmeyen kod 0x{dtc_code:04X} - üretici belgelerine bakınız"


def format_dtc(dtc_code: int, status: int = 0) -> dict:
    """DTC kodunu Türkçe format dict olarak döndür."""
    flags = []
    if status & 0x80:
        flags.append("Uyarı lambası YANIK")
    if status & 0x40:
        flags.append("Mevcut arıza")
    if status & 0x20:
        flags.append("Bekleyen arıza")
    if status & 0x10:
        flags.append("Geçmiş arıza (saklı)")
    if status & 0x08:
        flags.append("Bu sürüş döngüsünde tespit edildi")

    return {
        "code": f"0x{dtc_code:04X}",
        "status_byte": f"0x{status:02X}",
        "flags": flags or ["Statü bilgisi yok"],
    }
