"""
K+DCAN USB kablo taşıyıcısı (FTDI tabanlı).
INPA için kullanılan klasik 20-pin yuvarlak BMW konektörüne giden kablo.

FTDI USB-Serial olarak görünür. K-line modu (KKL) ve D-CAN modu arasında
buton/anahtar ile geçiş yapılır - bu kablo türlerinde donanım seçimi vardır.

K-line modu: 10400 baud, fast init ile direkt KWP2000 paketi.
"""
import time
import logging
import serial
from typing import Optional

logger = logging.getLogger(__name__)


class KDCANError(Exception):
    pass


class KDCANTransport:
    """
    K+DCAN kablo - K-line modu (BMW E46/E53/E39 için tipik kullanım).
    """

    TIMEOUT = 2.0

    def __init__(self, port: str, baudrate: int = 10400):
        self.port = port
        self.baudrate = baudrate
        self.ser: Optional[serial.Serial] = None

    def connect(self) -> None:
        self.ser = serial.Serial(
            self.port,
            self.baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=self.TIMEOUT,
            write_timeout=self.TIMEOUT,
            rtscts=False,
            dsrdtr=False,
        )
        time.sleep(0.2)
        self._fast_init()

    def disconnect(self) -> None:
        if self.ser and self.ser.is_open:
            self.ser.close()

    def _fast_init(self) -> None:
        """
        KWP2000 Fast Init dizisi:
        25ms LOW + 25ms HIGH (BREAK) sonra StartCommunication isteği.
        """
        # FTDI üzerinden BREAK gönder
        self.ser.break_condition = True
        time.sleep(0.025)
        self.ser.break_condition = False
        time.sleep(0.025)
        self.ser.reset_input_buffer()
        logger.info("K-line fast init tamamlandı")

    def send_frame(self, frame: bytes, expect_response: bool = True) -> bytes:
        """KWP2000 frame'ini doğrudan K-line'a yaz, yanıtı oku."""
        if not self.ser:
            raise KDCANError("Bağlantı yok")

        logger.debug("KDCAN TX: %s", frame.hex(" "))
        self.ser.reset_input_buffer()
        self.ser.write(frame)
        self.ser.flush()

        # K-line yarı dubleks - kendi gönderdiğimizin echo'sunu da okuruz
        echo = self.ser.read(len(frame))
        if len(echo) != len(frame):
            logger.warning(
                "Eksik echo: %d/%d bayt", len(echo), len(frame)
            )

        if not expect_response:
            return b""

        # ECU yanıtı için kısa bekleme
        time.sleep(0.05)
        return self._read_response()

    def read_frame(self) -> bytes:
        """Sonraki yanıt frame'ini oku."""
        return self._read_response()

    def _read_response(self) -> bytes:
        """KWP2000 yanıt frame'ini topla."""
        buf = bytearray()
        deadline = time.time() + self.TIMEOUT
        expected_len = None

        while time.time() < deadline:
            chunk = self.ser.read(64)
            if chunk:
                buf.extend(chunk)
                # Başlığı okuduktan sonra uzunluğu hesapla
                if expected_len is None and len(buf) >= 4:
                    fmt = buf[0]
                    plen = fmt & 0x3F
                    if plen == 0 and len(buf) >= 4:
                        plen = buf[3]
                        expected_len = 4 + plen + 1
                    elif plen > 0:
                        expected_len = 3 + plen + 1
                if expected_len and len(buf) >= expected_len:
                    break

        if not buf:
            raise KDCANError("ECU'dan yanıt yok")

        logger.debug("KDCAN RX: %s", buf.hex(" "))
        return bytes(buf)
