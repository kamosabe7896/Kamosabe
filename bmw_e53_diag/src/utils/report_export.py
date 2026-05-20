"""
CSV/PDF rapor dışa aktarma yardımcıları.
"""
import csv
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict

logger = logging.getLogger(__name__)


def get_report_dir() -> Path:
    d = Path.home() / "KemosabeX5" / "raporlar"
    d.mkdir(parents=True, exist_ok=True)
    return d


def export_dtcs_csv(module_short: str, dtcs: List[Dict], file_path: str = None) -> str:
    """DTC'leri CSV'ye yaz."""
    if file_path is None:
        fname = f"DTC_{module_short}_{datetime.now():%Y%m%d_%H%M%S}.csv"
        file_path = str(get_report_dir() / fname)

    with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Tarih", datetime.now().strftime("%d.%m.%Y %H:%M:%S")])
        writer.writerow(["Modül", module_short])
        writer.writerow([])
        writer.writerow(["Kod", "Statü Baytı", "Durum", "Açıklama"])
        for d in dtcs:
            writer.writerow([
                d.get("code", ""),
                d.get("status_byte", ""),
                ", ".join(d.get("flags", [])),
                d.get("aciklama", ""),
            ])
    logger.info("DTC CSV oluşturuldu: %s", file_path)
    return file_path


def export_live_data_csv(module_short: str, snapshots: List[List[Dict]],
                         file_path: str = None) -> str:
    """
    Canlı veri snapshot'larını CSV'ye yaz.
    snapshots: [[{id, isim, deger, birim}, ...], ...] (her okuma bir liste)
    """
    if file_path is None:
        fname = f"CanliVeri_{module_short}_{datetime.now():%Y%m%d_%H%M%S}.csv"
        file_path = str(get_report_dir() / fname)

    if not snapshots:
        return file_path

    # İlk snapshot'tan kolon isimlerini al
    headers = ["Zaman"] + [f"{d['isim']} ({d['birim']})" for d in snapshots[0]]

    with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Modül", module_short])
        writer.writerow([])
        writer.writerow(headers)
        for snap in snapshots:
            row = [datetime.now().strftime("%H:%M:%S.%f")[:-3]]
            for item in snap:
                val = item.get("deger")
                row.append(str(val) if val is not None else "")
            writer.writerow(row)
    logger.info("Canlı veri CSV oluşturuldu: %s", file_path)
    return file_path


def export_cbs_csv(cbs_records: List[Dict], file_path: str = None) -> str:
    """CBS servis kayıtlarını CSV'ye yaz."""
    if file_path is None:
        fname = f"CBS_{datetime.now():%Y%m%d_%H%M%S}.csv"
        file_path = str(get_report_dir() / fname)

    with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["CBS Servis Raporu"])
        writer.writerow(["Tarih", datetime.now().strftime("%d.%m.%Y %H:%M:%S")])
        writer.writerow([])
        writer.writerow(["Servis", "Kalan KM", "Kalan Gün", "Tahmini Tarih"])
        for r in cbs_records:
            writer.writerow([
                r.get("ad", ""),
                r.get("kalan_km", ""),
                r.get("kalan_gun", ""),
                r.get("tahmini_tarih", ""),
            ])
    return file_path
