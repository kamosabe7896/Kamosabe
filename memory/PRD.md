# Kemosabe X5 — PRD

## Orijinal Problem
Kullanıcı, BMW X5 E53 (2002) için "INPA + ISTA+ (Rheingold)" düzeyinde tüm modüllere (DME, EGS şanzıman, DSC, SRS, IKE, LCM, GM, EWS, transfer kutusu, vb.) erişebilen bir teşhis programı istedi. Başta Android mobil istedi, sonra "Windows flash bellekten çalışan .exe" formatına geçildi. Proje adı: **Kemosabe X5**. Arayüz tamamen Türkçe.

## Çözüm Yaklaşımı
- **BMW'nin tescilli yazılımları (INPA/ISTA/EDIABAS/SGBD) kullanılmadı**.
- Açık standart **KWP2000 (ISO 14230)** protokol motoru sıfırdan yazıldı.
- Topluluk tarafından dokümante edilmiş E53 modül adresleri ve PID'leri kullanıldı.
- **Python 3.11 + PyQt6** masaüstü uygulaması, **PyInstaller** ile tek dosya `.exe`.
- Bağlantı katmanı: **ELM327** (Bluetooth/USB) + **K+DCAN** (FTDI seri).

## Kullanıcı Personası
- DIY BMW E53 sahibi (mekanik bilgili, kendi aracını okumak/sıfırlamak istiyor)
- Türkçe arayüz ister, ücretsiz bağımsız çözüm arar
- Servise para vermeden yağ servisi sıfırlama, DTC silme, adaptasyon reset yapmak ister

## Mimari (Çekirdek)
```
main.py
└── src/
    ├── protocol/   KWP2000 + ELM327 + K+DCAN taşıyıcılar
    ├── modules/    Modül soyutlaması + aktif testler
    ├── data/       E53 modül adresleri, DTC ve PID veritabanları (Türkçe)
    ├── ui/         PyQt6 koyu otomotiv tema + sekme tabanlı arayüz
    └── utils/      Logger
tests/              Birim testler (donanım gerektirmez)
.github/workflows/  Otomatik Windows .exe build
```

## Tamamlananlar (Iter 3 — Mayıs 2026)
- [x] **Çoklu Araç Profili Sistemi** — `src/data/vehicles/` altında profil registry
- [x] **4 BMW E-serisi profili:**
  - E53 (X5 SUV, 1999-2006) — 20 modül
  - E46 (3-Serisi, 1998-2006) — 18 modül (SMG dahil)
  - E39 (5-Serisi, 1995-2003) — 19 modül (M5 S62 dahil)
  - E60 (5-Serisi, 2003-2010) — 16 modül (CAS + JBE dahil)
- [x] **Başlangıçta araç seçim diyaloğu** (ikon + yıl + tip + modül sayısı)
- [x] **Çalışma sırasında araç değiştirme** — banner'da "Araç" butonu, otomatik temizleme
- [x] **Dinamik welcome ekranı** — seçilen araca göre modül özeti ve bilgi
- [x] 26/26 birim test ✓, ruff lint temiz ✓
- [x] 4 farklı profil için pencere oluşturma testi ✓

## Tamamlananlar (Iter 2 — Mayıs 2026)
- [x] **CBS / Servis Yönetimi** — 8 servis türü (Yağ, Inspection, Fren balatası ön/arka, Fren hidroliği, Mikrofiltre, Egzoz, TÜV), oku/sıfırla/manuel yaz
- [x] **CSV Dışa Aktarma** — DTC, canlı veri kayıtları ve CBS için (UTF-8 BOM, Excel uyumlu)
- [x] **Gerçek zamanlı grafik** — pyqtgraph ile çoklu PID çizimi, checkbox tabanlı seçim, 10 renkli eğri
- [x] **Canlı veri kayıt motoru** — başlat/durdur, kullanıcı seçtiği yere CSV
- [x] 18/18 birim test ✓ (CBS encode/decode + CSV format doğrulama dahil)
- [x] Ruff lint temiz ✓

## Tamamlananlar (Iter 1 — Mayıs 2026)
- [x] Proje adı: **Kemosabe X5**
- [x] KWP2000 protokol motoru (servis 0x10, 0x14, 0x18, 0x1A, 0x21, 0x27, 0x30, 0x31, 0x3E)
- [x] ELM327 taşıyıcı (Bluetooth/USB) — Protocol 5 (ISO 14230 fast init)
- [x] K+DCAN taşıyıcı (FTDI seri port, manuel fast init)
- [x] 20 E53 modülü tanımlı: DME M54/M62/N62, DDE M57, EGS 5HP19/5HP24/6HP26, VGSG, DSC, SRS, IKE, LCM, GM, EWS, IHKA, EHC, PDC, NAVI, RAD, RLS
- [x] ~150 DTC Türkçe açıklama veritabanı
- [x] DME/EGS/DSC için canlı veri PID tabloları (formül + birim)
- [x] Aktif testler: DISA, VANOS, fan, EWP, SAP, DSC pre-charge, EGS adapt reset, CBS servis reset
- [x] PyQt6 ana pencere + modül sekmeleri (DTC, canlı veri, aktif test, ECU info)
- [x] Bağlantı diyaloğu (port tarama + adaptör türü tahmini)
- [x] Worker thread yapısı (UI bloklamaz)
- [x] Tester Present otomatik gönderimi (oturum canlı kalır)
- [x] PyInstaller spec + build.bat + GitHub Actions otomatik build
- [x] Türkçe README + sorun giderme kılavuzu
- [x] 11/11 birim test ✓ • Ruff lint temiz ✓

## Doğrulama Durumu
- **Mantıksal/protokol doğrulama:** ✓ 11 birim test geçti (KWP2000 frame, DTC parse, NRC handling, PID formülleri)
- **Donanım doğrulaması:** ❌ Mümkün değil — bu ortamda K+DCAN kablo / OBD-II soket / BMW E53 yok. Kullanıcı kendi aracında test edecek.

## Bilinen Sınırlar (Yasal Gerçeklik)
- ECU yazılımı flashlama yok (BMW imzalı dosya gerekir)
- EWS anahtar eşleme yok (CAS şifrelemesi + yasal sorun)
- Tam ISTA "guided diagnostics" veritabanı yok (kapsamı uygun değil)

## Geriye Kalan / Backlog

### P1 (yakın)
- [ ] CBS yazma (sadece okuma değil — servis aralığı manuel ayarlama)
- [ ] CSV/PDF rapor dışa aktarma (DTC + canlı veri kaydı)
- [ ] EHC hava süspansiyon kalibrasyonu
- [ ] DSC direksiyon açı sensörü sıfırlama

### P2
- [ ] Çoklu modül paralel canlı veri (dashboard görünümü)
- [ ] Grafik canlı veri (pyqtgraph zaten requirements'ta)
- [ ] Bluetooth direkt eşleştirme (Windows COM port atlamadan, bleak ile)
- [ ] Çoklu profil/araç desteği (E46, E39, E60 için modül haritaları)

### P3
- [ ] Otomatik DTC arama (Google/forum entegrasyonu)
- [ ] Topluluk DTC açıklaması katkı modu

## Sonraki Adımlar (Kullanıcı için)
1. K+DCAN kablosunu temin edin (FTDI çipli, ~30-50€)
2. Repo'yu GitHub'a push edin → otomatik `.exe` build
3. veya `build.bat` ile yerel build
4. `dist/KemosabeX5.exe` dosyasını USB'ye atıp aracınızda deneyin
