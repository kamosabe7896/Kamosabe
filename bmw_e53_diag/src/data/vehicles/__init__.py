"""
Araç profili registry — BMW E-serisi modelleri.
Her profil: kod, ad, yıllar, motor seçenekleri, modüller.

Mimari: tüm E-serisi BMW'ler KWP2000 (ISO 14230) K-line üzerinden konuşur.
Modül adresleri büyük ölçüde standarttır — fark, mevcut modüller ve motor varyantlarındadır.
"""

# ---- Ortak (paylaşılan) modül adresleri ----
COMMON_MODULES = {
    "dsc": {
        "name": "DSC (ABS/ESP) - Bosch 5.7",
        "short": "DSC",
        "address": 0x56,
        "protocol": "kwp2000_kline",
        "description": "Dinamik denge kontrolü + ABS",
    },
    "srs": {
        "name": "SRS (Hava Yastığı) - MRS",
        "short": "SRS",
        "address": 0x40,
        "protocol": "kwp2000_kline",
        "description": "Çoklu kısıtlama sistemi",
    },
    "ike": {
        "name": "IKE (Gösterge Paneli) - Kombi",
        "short": "IKE",
        "address": 0x80,
        "protocol": "kwp2000_kline",
        "description": "Gösterge paneli + bordkomputer",
    },
    "lcm": {
        "name": "LCM (Işık Modülü) - LSZ",
        "short": "LCM",
        "address": 0xD0,
        "protocol": "kwp2000_kline",
        "description": "Aydınlatma kontrol modülü",
    },
    "gm": {
        "name": "GM (Genel Modül) - ZKE",
        "short": "GM",
        "address": 0x00,
        "protocol": "kwp2000_kline",
        "description": "Merkezi kilit + cam + sunroof",
    },
    "ews": {
        "name": "EWS (İmmobilizer) - EWS3",
        "short": "EWS",
        "address": 0x44,
        "protocol": "kwp2000_kline",
        "description": "Elektronik araç güvenliği",
    },
    "ihka": {
        "name": "IHKA (Otomatik Klima)",
        "short": "IHKA",
        "address": 0xA4,
        "protocol": "kwp2000_kline",
        "description": "Entegre ısıtma/klima",
    },
    "rls": {
        "name": "RLS (Yağmur/Işık Sensörü)",
        "short": "RLS",
        "address": 0xB0,
        "protocol": "kwp2000_kline",
        "description": "Yağmur ve ışık sensörü",
    },
    "pdc": {
        "name": "PDC (Park Sensörü)",
        "short": "PDC",
        "address": 0x60,
        "protocol": "kwp2000_kline",
        "description": "Park yardım sensörü",
    },
    "radio": {
        "name": "RAD (Radyo)",
        "short": "RAD",
        "address": 0x68,
        "protocol": "kwp2000_kline",
        "description": "Radyo modülü",
    },
    "navi": {
        "name": "NAVI (Navigasyon) - MK3/MK4",
        "short": "NAVI",
        "address": 0xC8,
        "protocol": "kwp2000_kline",
        "description": "Navigasyon bilgisayarı",
    },
}


def _make_dme(name: str, applies_to: list, description: str) -> dict:
    return {
        "name": f"DME (Motor Beyni) - {name}",
        "short": "DME",
        "address": 0x12,
        "protocol": "kwp2000_kline",
        "applies_to": applies_to,
        "description": description,
    }


def _make_dde(name: str, applies_to: list, description: str) -> dict:
    return {
        "name": f"DDE (Dizel Motor Beyni) - {name}",
        "short": "DDE",
        "address": 0x12,
        "protocol": "kwp2000_kline",
        "applies_to": applies_to,
        "description": description,
    }


def _make_egs(name: str, applies_to: list, description: str) -> dict:
    return {
        "name": f"EGS (Şanzıman Beyni) - {name}",
        "short": "EGS",
        "address": 0x32,
        "protocol": "kwp2000_kline",
        "applies_to": applies_to,
        "description": description,
    }


# ============ BMW X5 E53 (1999-2006) ============
E53_PROFILE = {
    "code": "E53",
    "ad": "BMW X5 E53",
    "yillar": "1999–2006",
    "tip": "SUV",
    "ikon": "🚙",
    "modules": {
        "dme_m54": _make_dme("M54 6 Sil. (3.0i)", ["3.0i"], "Siemens MS43 - 2000-2006"),
        "dme_m62": _make_dme("M62TU 4.4 V8", ["4.4i", "4.6is"], "Bosch ME7.2"),
        "dme_n62": _make_dme("N62 4.4/4.8 V8", ["4.4i (FL)", "4.8is"], "Bosch ME9.2 Valvetronic"),
        "dde_m57": _make_dde("M57 3.0d", ["3.0d"], "M57D30 dizel"),
        "egs_5hp19": _make_egs("ZF 5HP19", ["3.0i"], "5-vites otomatik"),
        "egs_5hp24": _make_egs("ZF 5HP24", ["4.4i", "4.6is"], "5-vites otomatik"),
        "egs_6hp26": _make_egs("ZF 6HP26", ["4.8is"], "6-vites otomatik"),
        "vgsg": {
            "name": "VGSG (Transfer Kutusu)",
            "short": "VGSG", "address": 0x6F,
            "protocol": "kwp2000_kline",
            "description": "NV-125/NV-225 transfer kutusu",
        },
        "ehc": {
            "name": "EHC (Hava Süspansiyon)",
            "short": "EHC", "address": 0x73,
            "protocol": "kwp2000_kline",
            "description": "Arka hava süspansiyon (opsiyonel)",
        },
        **COMMON_MODULES,
    },
}

# ============ BMW 3-Serisi E46 (1998-2006) ============
E46_PROFILE = {
    "code": "E46",
    "ad": "BMW 3-Serisi E46",
    "yillar": "1998–2006",
    "tip": "Sedan / Coupe / Compact / Touring",
    "ikon": "🏎️",
    "modules": {
        "dme_ms42": _make_dme("MS42 - M52TU", ["320i", "323i", "328i (eski)"], "Siemens MS42 - 1998-2000"),
        "dme_ms43": _make_dme("MS43 - M54", ["320i", "325i", "330i"], "Siemens MS43 - 2000-2006"),
        "dme_me72": _make_dme("ME7.2 - M62/S62", ["M3 CSL/E46 M3"], "S54B32 motoru"),
        "dde_m47": _make_dde("M47 - 2.0d", ["320d"], "M47D20 dizel"),
        "dde_m57_e46": _make_dde("M57 - 3.0d", ["330d"], "M57D30 dizel"),
        "egs_5hp19": _make_egs("ZF 5HP19", ["320i/325i/330i/330d"], "5-vites otomatik"),
        "smg": {
            "name": "SMG (Sıralı Manuel Şanzıman)",
            "short": "SMG", "address": 0x35,
            "protocol": "kwp2000_kline",
            "description": "M3 CSL / opsiyonel SMG II",
        },
        **COMMON_MODULES,
    },
}

# ============ BMW 5-Serisi E39 (1995-2003) ============
E39_PROFILE = {
    "code": "E39",
    "ad": "BMW 5-Serisi E39",
    "yillar": "1995–2003",
    "tip": "Sedan / Touring",
    "ikon": "🚗",
    "modules": {
        "dme_ms41": _make_dme("MS41 - M52", ["520i", "523i", "528i"], "1995-1998"),
        "dme_ms42": _make_dme("MS42 - M52TU", ["520i", "523i", "528i (FL)"], "1998-2000"),
        "dme_ms43": _make_dme("MS43 - M54", ["520i", "525i", "530i"], "2000-2003"),
        "dme_me72_v8": _make_dme("ME7.2 - M62TU", ["540i"], "Bosch ME7.2"),
        "dme_ms_s62": _make_dme("MSS52 - S62", ["M5 E39"], "S62B50 motor"),
        "dde_m57_e39": _make_dde("M57 - 3.0d", ["530d"], "M57D30 dizel"),
        "egs_5hp24": _make_egs("ZF 5HP24", ["530i/530d/540i"], "5-vites otomatik"),
        "egs_5hp30": _make_egs("ZF 5HP30", ["540i (erken)"], "5-vites otomatik (heavy duty)"),
        **COMMON_MODULES,
    },
}

# ============ BMW 5-Serisi E60/E61 (2003-2010) ============
# Not: E60 facelift sonrası bazı modüller D-CAN'a geçer
E60_PROFILE = {
    "code": "E60",
    "ad": "BMW 5-Serisi E60/E61",
    "yillar": "2003–2010",
    "tip": "Sedan / Touring",
    "ikon": "🚘",
    "modules": {
        "dme_ms45": _make_dme("MSV70 / MSV80 - N52", ["523i", "525i", "528i", "530i"],
                              "N52B25/N52B30 - 2005+"),
        "dme_me9": _make_dme("ME9 - N62", ["540i", "550i"], "N62B40/B48 V8"),
        "dde_m57tu2": _make_dde("M57TÜ2 - 3.0d", ["530d", "535d"], "M57D30TU2"),
        "egs_6hp19": _make_egs("ZF 6HP19", ["523i/525i/530i"], "6-vites otomatik"),
        "egs_6hp26": _make_egs("ZF 6HP26", ["530i/530d/540i"], "6-vites otomatik"),
        "cas": {
            "name": "CAS (Anahtarsız Erişim Sistemi)",
            "short": "CAS", "address": 0x40,
            "protocol": "kwp2000_kline",
            "description": "EWS yerine - CAS3/CAS3+",
        },
        "jbe": {
            "name": "JBE (Yük Beyni)",
            "short": "JBE", "address": 0x00,
            "protocol": "kwp2000_kline",
            "description": "GM/ZKE yerine - Junction Box",
        },
        **{k: v for k, v in COMMON_MODULES.items() if k not in ("ews", "gm")},
    },
}


# ============ Tüm profiller ============
VEHICLE_PROFILES = {
    "E53": E53_PROFILE,
    "E46": E46_PROFILE,
    "E39": E39_PROFILE,
    "E60": E60_PROFILE,
}


def get_profile(code: str) -> dict:
    """Profil kodu ile getir (örn. 'E53')."""
    return VEHICLE_PROFILES.get(code.upper())


def list_profiles() -> list:
    """Tüm araç profillerini listele."""
    return [
        {
            "code": p["code"],
            "ad": p["ad"],
            "yillar": p["yillar"],
            "tip": p["tip"],
            "ikon": p["ikon"],
            "modul_sayisi": len(p["modules"]),
        }
        for p in VEHICLE_PROFILES.values()
    ]
