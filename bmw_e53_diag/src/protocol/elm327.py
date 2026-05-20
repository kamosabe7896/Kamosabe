"""
ELM327 taşıyıcı katmanı (Bluetooth ve USB).
KWP2000 paketlerini ELM327'nin AT komutları üzerinden K-line'a aktarır.
"""
import time
import logging
import serial
from typing import Optional

logger = logging.getLogger(__name__)


class ELM327Error(Exception):
    pass


class ELM327Transport:
    """
    ELM327 v1.5+ Bluetooth veya USB adaptör.
    BMW K-line için protokol 5 (ISO 14230-4 KWP, fast init) kullanılır.
    """

    PROMPT = b">"
    TIMEOUT = 3.0

    def __init__(self, port: str, baudrate: int = 38400):
        self.port = port
        self.baudrate = baudrate
        self.ser: Optional[serial.Serial] = None
        self._current_header: Optional[str] = None

    def connect(self) -> None:
        self.ser = serial.Serial(
            self.port,
            self.baudrate,
            timeout=self.TIMEOUT,
            write_timeout=self.TIMEOUT,
        )
        time.sleep(0.5)
        self._init_elm327()

    def disconnect(self) -> None:
        if self.ser and self.ser.is_open:
            try:
                self._at("PC")  # Protocol Close
            except Exception:
                pass
            self.ser.close()

    def _at(self, cmd: str, wait: float = 0.1) -> str:
        """ELM327 AT komutu gönder, yanıtı döndür."""
        if not self.ser:
            raise ELM327Error("Bağlantı yok")
        self.ser.reset_input_buffer()
        full = f"AT{cmd}\r"
        self.ser.write(full.encode("ascii"))
        self.ser.flush()
        time.sleep(wait)
        return self._read_until_prompt()

    def _send_text(self, hex_data: str) -> str:
        """Ham hex veri gönder (KWP2000 paketi)."""
        if not self.ser:
            raise ELM327Error("Bağlantı yok")
        self.ser.reset_input_buffer()
        line = (hex_data + "\r").encode("ascii")
        self.ser.write(line)
        self.ser.flush()
        return self._read_until_prompt()

    def _read_until_prompt(self) -> str:
        buf = bytearray()
        deadline = time.time() + self.TIMEOUT
        while time.time() < deadline:
            chunk = self.ser.read(64)
            if chunk:
                buf.extend(chunk)
                if self.PROMPT in buf:
                    break
        text = buf.decode("ascii", errors="ignore")
        # ELM yanıtlarını temizle
        cleaned = text.replace("\r", "\n").replace(">", "").strip()
        logger.debug("ELM RX: %r", cleaned)
        return cleaned

    def _init_elm327(self) -> None:
        """ELM327'yi BMW K-line moduna hazırla."""
        # Reset
        self._at("Z", wait=1.5)
        # Echo off, linefeeds off
        self._at("E0")
        self._at("L0")
        # Boşluksuz hex çıktı
        self._at("S0")
        # Headers göster
        self._at("H1")
        # Otomatik formatı kapat
        self._at("CAF0")
        # Protokol: 5 = ISO 14230-4 KWP fast init
        resp = self._at("SP 5")
        if "OK" not in resp and "?" not in resp:
            logger.warning("ELM327 SP5 yanıtı: %s", resp)
        # KWP başlığını manuel kontrol edeceğiz - tam ham mod
        logger.info("ELM327 hazır")

    def send_frame(self, frame: bytes, expect_response: bool = True) -> bytes:
        """
        Tam KWP2000 frame (başlık + payload + checksum) gönder.
        ELM327, ATSH ile başlığı ayarlamayı bekler, ama ATTA / ATCRA ile
        ham gönderim modunda payload + son baytı checksum olarak işler.

        Burada ATH1 + tam hex gönderiyoruz. ELM otomatik checksum eklemediğinde
        biz checksum'u dahil ederiz, ATCS kapalı tutarız.
        """
        # ELM327'ye sadece payload'ı verelim, başlığı ATSH ile ayarlayalım
        # frame = [fmt, dest, src, payload..., checksum]
        header_hex = frame[:3].hex().upper()
        payload_hex = frame[3:-1].hex().upper()  # checksum'u ELM ekleyecek

        if header_hex != self._current_header:
            self._at(f"SH {header_hex[0:2]} {header_hex[2:4]} {header_hex[4:6]}")
            self._current_header = header_hex

        response_text = self._send_text(payload_hex)
        return self._parse_elm_response(response_text)

    def read_frame(self) -> bytes:
        """Devam yanıtı dinle (NRC 0x78 sonrası)."""
        text = self._read_until_prompt()
        return self._parse_elm_response(text)

    def _parse_elm_response(self, text: str) -> bytes:
        """ELM327 hex çıktısını bayta çevir, hata satırlarını ele."""
        if not text:
            raise ELM327Error("ECU'dan yanıt yok")

        upper = text.upper()
        for err in ("NO DATA", "UNABLE", "ERROR", "BUS INIT", "STOPPED",
                    "CAN ERROR", "BUS BUSY", "DATA ERROR"):
            if err in upper:
                raise ELM327Error(f"ELM327 hatası: {text.strip()}")

        # Boşlukları ve satır sonlarını temizle
        hex_str = "".join(c for c in text if c in "0123456789ABCDEFabcdef")
        if len(hex_str) % 2 != 0:
            raise ELM327Error(f"Tek sayıda hex karakter: {text!r}")
        return bytes.fromhex(hex_str)

    def get_voltage(self) -> float:
        """Akü voltajını ELM327'den al."""
        resp = self._at("RV")
        try:
            return float(resp.replace("V", "").strip())
        except ValueError:
            return 0.0
