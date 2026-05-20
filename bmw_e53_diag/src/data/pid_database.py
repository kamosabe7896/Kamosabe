"""
BMW E53 Canlı Veri PID'leri (Local Identifier'lar).
KWP2000 servis 0x21 (ReadDataByLocalID) ile okunur.
"""

# DME M54/M62 canlı veri tanımları (Local ID -> {name, formula, unit})
# Bunlar M54 için EDIABAS dokümantasyonundan alınmıştır.
DME_LIVE_DATA = {
    0x01: {
        "name": "Motor devri (RPM)",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.5,
        "unit": "d/d",
    },
    0x02: {
        "name": "Araç hızı",
        "bytes": 1,
        "formula": lambda b: b[0],
        "unit": "km/s",
    },
    0x03: {
        "name": "Soğutucu sıvı sıcaklığı",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.75 - 48.0,
        "unit": "°C",
    },
    0x04: {
        "name": "Yağ sıcaklığı",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.75 - 48.0,
        "unit": "°C",
    },
    0x05: {
        "name": "Emme havası sıcaklığı (IAT)",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.75 - 48.0,
        "unit": "°C",
    },
    0x06: {
        "name": "Hava kütlesi (MAF)",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.1,
        "unit": "kg/s",
    },
    0x07: {
        "name": "Gaz kelebeği açısı (PWG)",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.39215,
        "unit": "%",
    },
    0x08: {
        "name": "Akü voltajı",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.01,
        "unit": "V",
    },
    0x09: {
        "name": "Lambda - sıra 1 sensör 1",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.001,
        "unit": "λ",
    },
    0x0A: {
        "name": "Lambda - sıra 2 sensör 1",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.001,
        "unit": "λ",
    },
    0x0B: {
        "name": "Adaptasyon - rölanti sıra 1",
        "bytes": 2,
        "formula": lambda b: ((b[0] * 256 + b[1]) - 32768) * 0.01,
        "unit": "%",
    },
    0x0C: {
        "name": "Adaptasyon - rölanti sıra 2",
        "bytes": 2,
        "formula": lambda b: ((b[0] * 256 + b[1]) - 32768) * 0.01,
        "unit": "%",
    },
    0x0D: {
        "name": "Adaptasyon - kısmi yük sıra 1",
        "bytes": 2,
        "formula": lambda b: ((b[0] * 256 + b[1]) - 32768) * 0.01,
        "unit": "%",
    },
    0x0E: {
        "name": "Adaptasyon - kısmi yük sıra 2",
        "bytes": 2,
        "formula": lambda b: ((b[0] * 256 + b[1]) - 32768) * 0.01,
        "unit": "%",
    },
    0x0F: {
        "name": "Ateşleme avansı",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.375 - 24.0,
        "unit": "° KMA",
    },
    0x10: {
        "name": "Enjeksiyon süresi",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.004,
        "unit": "ms",
    },
    0x11: {
        "name": "VANOS giriş - hedef",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.375,
        "unit": "° KMA",
    },
    0x12: {
        "name": "VANOS giriş - mevcut",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.375,
        "unit": "° KMA",
    },
    0x13: {
        "name": "VANOS çıkış - hedef",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.375,
        "unit": "° KMA",
    },
    0x14: {
        "name": "VANOS çıkış - mevcut",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.375,
        "unit": "° KMA",
    },
    0x15: {
        "name": "Tekleme - silindir 1",
        "bytes": 1,
        "formula": lambda b: b[0],
        "unit": "say.",
    },
    0x16: {
        "name": "Tekleme - silindir 2",
        "bytes": 1,
        "formula": lambda b: b[0],
        "unit": "say.",
    },
    0x17: {
        "name": "Tekleme - silindir 3",
        "bytes": 1,
        "formula": lambda b: b[0],
        "unit": "say.",
    },
    0x18: {
        "name": "Tekleme - silindir 4",
        "bytes": 1,
        "formula": lambda b: b[0],
        "unit": "say.",
    },
    0x19: {
        "name": "Tekleme - silindir 5",
        "bytes": 1,
        "formula": lambda b: b[0],
        "unit": "say.",
    },
    0x1A: {
        "name": "Tekleme - silindir 6",
        "bytes": 1,
        "formula": lambda b: b[0],
        "unit": "say.",
    },
    0x20: {
        "name": "DISA klape pozisyonu",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.39215,
        "unit": "%",
    },
    0x21: {
        "name": "Soğutma fanı PWM",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.39215,
        "unit": "%",
    },
    0x22: {
        "name": "Elektrikli su pompası (EWP) PWM",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.39215,
        "unit": "%",
    },
}

# EGS (Şanzıman) canlı veri
EGS_LIVE_DATA = {
    0x01: {
        "name": "Şanzıman yağ sıcaklığı",
        "bytes": 1,
        "formula": lambda b: b[0] - 50.0,
        "unit": "°C",
    },
    0x02: {
        "name": "Türbin devri",
        "bytes": 2,
        "formula": lambda b: b[0] * 256 + b[1],
        "unit": "d/d",
    },
    0x03: {
        "name": "Çıkış devri",
        "bytes": 2,
        "formula": lambda b: b[0] * 256 + b[1],
        "unit": "d/d",
    },
    0x04: {
        "name": "Mevcut vites",
        "bytes": 1,
        "formula": lambda b: b[0],
        "unit": "vites",
    },
    0x05: {
        "name": "Hedef vites",
        "bytes": 1,
        "formula": lambda b: b[0],
        "unit": "vites",
    },
    0x06: {
        "name": "Vites seçici pozisyonu",
        "bytes": 1,
        "formula": lambda b: b[0],
        "unit": "kod",
    },
    0x07: {
        "name": "Tork konvertör kavrama (TCC) basıncı",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.05,
        "unit": "bar",
    },
    0x08: {
        "name": "Ana hat basıncı",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.1,
        "unit": "bar",
    },
    0x09: {
        "name": "Akü voltajı",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.01,
        "unit": "V",
    },
    0x0A: {
        "name": "Kavrama kayması (slip)",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.1,
        "unit": "d/d",
    },
}

# DSC (ABS) canlı veri
DSC_LIVE_DATA = {
    0x01: {
        "name": "Ön sol teker hızı",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.1,
        "unit": "km/s",
    },
    0x02: {
        "name": "Ön sağ teker hızı",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.1,
        "unit": "km/s",
    },
    0x03: {
        "name": "Arka sol teker hızı",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.1,
        "unit": "km/s",
    },
    0x04: {
        "name": "Arka sağ teker hızı",
        "bytes": 2,
        "formula": lambda b: (b[0] * 256 + b[1]) * 0.1,
        "unit": "km/s",
    },
    0x05: {
        "name": "Direksiyon açısı",
        "bytes": 2,
        "formula": lambda b: ((b[0] * 256 + b[1]) - 32768) * 0.1,
        "unit": "°",
    },
    0x06: {
        "name": "Yaw rate (savrulma)",
        "bytes": 2,
        "formula": lambda b: ((b[0] * 256 + b[1]) - 32768) * 0.005,
        "unit": "°/s",
    },
    0x07: {
        "name": "Enine ivme",
        "bytes": 1,
        "formula": lambda b: (b[0] - 128) * 0.1,
        "unit": "m/s²",
    },
    0x08: {
        "name": "Fren ana basıncı",
        "bytes": 1,
        "formula": lambda b: b[0] * 0.5,
        "unit": "bar",
    },
}

LIVE_DATA_TABLES = {
    "DME": DME_LIVE_DATA,
    "EGS": EGS_LIVE_DATA,
    "DSC": DSC_LIVE_DATA,
}
