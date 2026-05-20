# Kemosabe X5

**BMW X5 E53 (1999–2006) için Türkçe Profesyonel Teşhis Uygulaması**

Tek dosya Windows uygulaması — USB belleğe kopyalayıp herhangi bir Windows 10/11 makinede çalıştırabilirsiniz. Kurulum gerektirmez.

---

## ✨ Özellikler

- **🚗 4 Araç profili:** BMW X5 E53 (SUV), 3-Serisi E46, 5-Serisi E39, 5-Serisi E60/E61 — başlangıçta seçim, çalışırken değiştirilebilir
- **70+ modül desteği toplam** (her araçta 16-20 modül): DME (M52/M54/N62/MS41-45/ME7-9), DDE (M47/M57), EGS (5HP19/24/30, 6HP19/26), VGSG, SMG, DSC, SRS, IKE, LCM, GM, EWS/CAS, IHKA, EHC, PDC, NAVI, Radyo, JBE
- **Arıza kodu (DTC) okuma/silme** — Türkçe açıklama veritabanı ile
- **Canlı veri okuma** — motor (RPM, sıcaklık, MAF, lambda, VANOS, tekleme), şanzıman (yağ sıcaklığı, türbin devri, vites), ABS (teker hızları, direksiyon açısı)
- **Gerçek zamanlı grafik** — pyqtgraph ile çoklu PID çizimi (10 renk)
- **Canlı veri CSV kayıt motoru** — başlat/durdur, kullanıcı seçtiği yere CSV
- **DTC + CBS raporları** — CSV dışa aktarma (Excel uyumlu UTF-8 BOM)
- **CBS / Servis yönetimi** — yağ servisi, inspection, fren balatası ön/arka, fren hidroliği, mikrofiltre, egzoz, TÜV — oku/sıfırla/manuel km+gün yaz
- **Aktif testler:** DISA, VANOS, fan, ikincil hava pompası (SAP), elektrikli su pompası (EWP), DSC pre-charge, EGS adapt reset
- **Adaptasyon sıfırlama:** motor (MAF/lambda/rölanti), şanzıman (vites geçiş öğrenmesi)
- **İki adaptör desteği:** K+DCAN USB kablo (FTDI) **veya** Bluetooth/USB ELM327
- **Koyu otomotiv arayüz** — tamamen Türkçe

---

## 🚀 Hızlı Başlangıç

### Hazır .exe ile (Önerilir)
1. `KemosabeX5.exe` dosyasını USB belleğe kopyalayın
2. K+DCAN kablo kullanacaksanız [FTDI VCP sürücüsünü](https://ftdichip.com/drivers/vcp-drivers/) kurun
3. Bluetooth ELM327 kullanacaksanız Windows'tan eşleştirin
4. Adaptörü aracın OBD-II soketine takın, kontağı 2. konuma getirin
5. `KemosabeX5.exe` dosyasını çift tıklayın
6. **Araca Bağlan** → portu seçin → modülü çift tıklayın

### Kaynak koddan çalıştırma
```bash
git clone <repo>
cd kemosabe-x5
python -m venv venv
venv\Scripts\activate         # Windows
pip install -r requirements.txt
python main.py
```

### .exe derleme (kendi makinenizde)
```bash
build.bat
```
veya manuel:
```bash
pip install pyinstaller
pyinstaller --clean --noconfirm kemosabe_x5.spec
```
Çıktı: `dist/KemosabeX5.exe`

---

## 🔌 Adaptör Önerileri

| Adaptör | Bağlantı | Kapsama | Notlar |
|---|---|---|---|
| **K+DCAN OBD kablo** (FTDI çipli) | USB | **Tüm modüller** | INPA için kullanılan klasik kablo — en geniş erişim |
| **ELM327 v1.5+** | Bluetooth / USB | DME tam, diğer modüller kısıtlı | Ucuz ve yaygın, ama K-line tüm modüllere erişemeyebilir |

**Önemli:** ELM327 v2.x klonlar bazen K-line için yetersiz kalır. **gerçek v1.5 (FTDI/orijinal) veya K+DCAN** önerilir.

---

## 🧱 Mimari

```
kemosabe-x5/
├── main.py                          # Ana giriş
├── kemosabe_x5.spec                 # PyInstaller yapılandırması
├── build.bat                        # Tek tık derleme
├── requirements.txt
├── .github/workflows/build.yml      # Otomatik .exe build
└── src/
    ├── protocol/
    │   ├── kwp2000.py               # ISO 14230 protokol motoru
    │   ├── elm327.py                # ELM327 taşıyıcı
    │   ├── kdcan.py                 # K+DCAN FTDI taşıyıcı
    │   └── port_scanner.py
    ├── modules/
    │   ├── base.py                  # Modül soyutlaması
    │   └── active_tests.py          # Aktif test rutinleri
    ├── data/
    │   ├── e53_modules.py           # 18 E53 modülünün adresleri
    │   ├── dtc_database.py          # Türkçe DTC açıklamaları
    │   └── pid_database.py          # Canlı veri PID tanımları
    ├── ui/
    │   ├── main_window.py           # Ana pencere
    │   ├── connection_dialog.py     # Adaptör seçimi
    │   ├── module_tab.py            # Modül teşhis ekranı
    │   └── styles.py                # Koyu otomotiv tema
    └── utils/
        └── logger.py
```

---

## ⚠️ Yasal ve Teknik Bilgi

- Kemosabe X5 **BMW AG ile ilişkili değildir**. BMW INPA, ISTA, Rheingold, EDIABAS, Tool32 ve SGBD dosyaları BMW AG'nin tescilli yazılımlarıdır ve bu projede **kullanılmamıştır**.
- Uygulama, açık standart olan **KWP2000 (ISO 14230)** protokolünü ve topluluk tarafından dokümante edilmiş E53 modül adres/komut bilgilerini kullanır.
- **Yapamayacakları:** ECU yazılımı flashlamak, EGS programlamak, EWS anahtar eşlemek, BMW imzalı kodlama yapmak (bunlar OEM lisansı gerektirir).
- **Yapabilecekleri:** DTC oku/sil, canlı veri, aktif testler, adaptasyon sıfırlama, servis sıfırlama.
- Aracınızda gerçekleştirilen her işlemden **kullanıcı sorumludur**. Adaptasyon sıfırlama, aktif test ve özellikle hava yastığı/EGS modülleriyle çalışırken üretici talimatlarına ve servis kılavuzlarına başvurun.

---

## 📋 Sistem Gereksinimleri

- Windows 10 veya 11 (x64)
- USB portu (K+DCAN için) veya Bluetooth (ELM327 için)
- ~80 MB disk alanı
- Yönetici hakkı **gerekmez**

---

## 🐛 Sorun Giderme

**"Port bulunamadı"**
- Adaptör USB'ye takılı mı? Aygıt Yöneticisi → "Bağlantı Noktaları (COM)" altında COM3, COM4 gibi gözükmeli
- K+DCAN için FTDI sürücüsü kurulu mu?
- Bluetooth ELM327 için Windows Ayarlar → Cihazlar → eşleştirildi mi? COM portunu kontrol edin

**"ECU'dan yanıt yok"**
- Kontak 2. konumda mı? (Çalıştırma değil)
- OBD-II soketi temiz mi?
- ELM327 adaptörünüz K-line destekliyor mu? (Bazı ucuz klonlar sadece CAN'dır)

**"Bağlanılıyor..." ekranında takılıyor**
- ELM327 baud hızı genelde 38400 — bazı klonlar 9600 kullanır, koddan değiştirebilirsiniz
- Akü voltajı 12V'un altında olmamalı

**Loglar nerede?**
- `C:\Users\<kullanıcı>\KemosabeX5\logs\` altında tarih damgalı dosyalar

---

## 🛣️ Yol Haritası

- [ ] Servis aralığı düzenleme (CBS yazma, sadece okuma değil)
- [ ] EHC hava süspansiyon kalibrasyonu
- [ ] DSC direksiyon açı sensörü sıfırlama
- [ ] CSV/PDF rapor dışa aktarma
- [ ] Çoklu modül paralel canlı veri
- [ ] Bluetooth direkt eşleştirme (Windows üzerinden değil)

---

## 📜 Lisans

MIT — özgürce kullanın, değiştirin, paylaşın.

---

**Kemosabe X5** ile aracınıza kendiniz müdahale edin. 🛠️
