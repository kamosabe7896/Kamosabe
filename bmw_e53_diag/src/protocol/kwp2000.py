"""
KWP2000 (ISO 14230) protokol uygulaması.
BMW E53 için K-line üzerinden modüllere düşük seviyeli erişim.

Servisler: 0x10, 0x14, 0x18, 0x21, 0x22, 0x27, 0x31, 0x3E
"""
import time
import logging
from typing import Optional, List, Tuple

logger = logging.getLogger(__name__)


class KWP2000Error(Exception):
    """KWP2000 protokol hatası."""
    pass


class NegativeResponseError(KWP2000Error):
    def __init__(self, service: int, nrc: int, nrc_text: str):
        self.service = service
        self.nrc = nrc
        self.nrc_text = nrc_text
        super().__init__(
            f"Servis 0x{service:02X} reddedildi: 0x{nrc:02X} - {nrc_text}"
        )


class KWP2000:
    """
    KWP2000 protokol katmanı.
    Aşağıdaki taşıyıcılarla çalışır:
      - ELM327 (Bluetooth/USB) - AT komutları üzerinden
      - K+DCAN (FTDI) - doğrudan seri portla
    """

    # Servis kodları
    SVC_START_SESSION = 0x10
    SVC_ECU_RESET = 0x11
    SVC_CLEAR_DTC = 0x14
    SVC_READ_DTC = 0x18
    SVC_READ_ECU_ID = 0x1A
    SVC_READ_DATA_LOCAL = 0x21
    SVC_READ_DATA_COMMON = 0x22
    SVC_SECURITY = 0x27
    SVC_IO_CONTROL_LOCAL = 0x30
    SVC_START_ROUTINE = 0x31
    SVC_STOP_ROUTINE = 0x32
    SVC_ROUTINE_RESULTS = 0x33
    SVC_WRITE_DATA_LOCAL = 0x3B
    SVC_TESTER_PRESENT = 0x3E

    # Diagnostic Session türleri
    SESSION_DEFAULT = 0x81
    SESSION_PROGRAMMING = 0x85
    SESSION_EXTENDED = 0x92

    def __init__(self, transport, ecu_address: int, tester_address: int = 0xF1):
        """
        transport: ELM327 veya KDCANTransport instance
        ecu_address: Hedef modül adresi (örn. DME=0x12, EGS=0x32)
        """
        self.transport = transport
        self.ecu_address = ecu_address
        self.tester_address = tester_address
        self._session_active = False

    # ---------- Düşük seviyeli mesajlaşma ----------
    def _build_header(self, payload_len: int) -> bytes:
        """KWP2000 fiziksel adresleme başlığı (3 byte)."""
        fmt = 0x80 | (payload_len & 0x3F)
        return bytes([fmt, self.ecu_address, self.tester_address])

    def _calc_checksum(self, data: bytes) -> int:
        return sum(data) & 0xFF

    def _send_raw(self, service: int, params: bytes = b"") -> bytes:
        """Servis isteğini gönder, ham cevap baytlarını döndür."""
        payload = bytes([service]) + params
        header = self._build_header(len(payload))
        frame = header + payload
        frame += bytes([self._calc_checksum(frame)])

        logger.debug("TX: %s", frame.hex(" "))
        response = self.transport.send_frame(frame, expect_response=True)
        logger.debug("RX: %s", response.hex(" "))

        return self._parse_response(response, service)

    def _parse_response(self, raw: bytes, expected_service: int) -> bytes:
        """Yanıttan başlık ve checksum'u çıkar, payload'ı döndür."""
        if len(raw) < 5:
            raise KWP2000Error(f"Çok kısa yanıt: {raw.hex(' ')}")

        # Başlık: [fmt, dest, src]  ->  payload  ->  [checksum]
        fmt = raw[0]
        plen = fmt & 0x3F
        if plen == 0:
            # uzun format
            plen = raw[3]
            payload = raw[4:4 + plen]
        else:
            payload = raw[3:3 + plen]

        if len(payload) == 0:
            raise KWP2000Error("Boş payload")

        # Negatif yanıt?
        if payload[0] == 0x7F:
            if len(payload) < 3:
                raise KWP2000Error("Bozuk negatif yanıt")
            svc = payload[1]
            nrc = payload[2]
            from src.data.e53_modules import KWP2000_NRC
            text = KWP2000_NRC.get(nrc, f"Bilinmeyen NRC 0x{nrc:02X}")
            if nrc == 0x78:
                # Cevap bekleniyor - tekrar dinle
                logger.debug("NRC 0x78 - bekleniyor...")
                time.sleep(0.1)
                second = self.transport.read_frame()
                return self._parse_response(second, expected_service)
            raise NegativeResponseError(svc, nrc, text)

        # Pozitif yanıt = istek + 0x40
        if payload[0] != (expected_service | 0x40):
            raise KWP2000Error(
                f"Beklenmeyen servis kodu: 0x{payload[0]:02X} "
                f"(beklenen 0x{expected_service | 0x40:02X})"
            )

        return payload[1:]

    # ---------- Yüksek seviyeli servisler ----------
    def start_session(self, session_type: int = SESSION_EXTENDED) -> bytes:
        """Teşhis oturumu başlat."""
        resp = self._send_raw(self.SVC_START_SESSION, bytes([session_type]))
        self._session_active = True
        return resp

    def stop_session(self) -> None:
        """Oturumu kapat."""
        try:
            self._send_raw(0x20, b"")
        except Exception:
            pass
        self._session_active = False

    def tester_present(self) -> None:
        """ECU'ya hayatta olduğunu bildir (her ~2sn'de bir)."""
        try:
            self._send_raw(self.SVC_TESTER_PRESENT, bytes([0x01]))
        except KWP2000Error:
            pass

    def read_ecu_identification(self, info_type: int = 0x9B) -> bytes:
        """ECU kimlik bilgisini oku (VIN, donanım, yazılım sürümü vb.)."""
        return self._send_raw(self.SVC_READ_ECU_ID, bytes([info_type]))

    def read_dtcs(self, status_filter: int = 0x00) -> List[Tuple[int, int]]:
        """
        Aktif/saklı DTC'leri oku.
        Dönüş: [(dtc_code, status_byte), ...]
        """
        # Servis 0x18: ReadDTCByStatus
        # Parametre: 0x00 = tüm DTC'ler, 0x02 = sadece aktif
        params = bytes([status_filter, 0xFF, 0x00])
        resp = self._send_raw(self.SVC_READ_DTC, params)

        if len(resp) < 1:
            return []

        count = resp[0]
        dtcs = []
        idx = 1
        for _ in range(count):
            if idx + 3 > len(resp):
                break
            dtc = (resp[idx] << 8) | resp[idx + 1]
            status = resp[idx + 2]
            dtcs.append((dtc, status))
            idx += 3
        return dtcs

    def clear_dtcs(self, group: int = 0xFF00) -> bool:
        """Tüm DTC'leri sil (0xFF00 = tümü)."""
        params = bytes([(group >> 8) & 0xFF, group & 0xFF])
        self._send_raw(self.SVC_CLEAR_DTC, params)
        return True

    def read_data_by_local_id(self, local_id: int) -> bytes:
        """Canlı veri oku (Local Identifier)."""
        return self._send_raw(self.SVC_READ_DATA_LOCAL, bytes([local_id]))

    def start_routine(self, routine_id: int, params: bytes = b"") -> bytes:
        """Rutin/aktif test başlat."""
        return self._send_raw(self.SVC_START_ROUTINE, bytes([routine_id]) + params)

    def stop_routine(self, routine_id: int) -> bytes:
        return self._send_raw(self.SVC_STOP_ROUTINE, bytes([routine_id]))

    def io_control(self, local_id: int, control: int, value: int = 0) -> bytes:
        """IO Control - aktif test (örn. DISA klape testi)."""
        return self._send_raw(
            self.SVC_IO_CONTROL_LOCAL,
            bytes([local_id, control, value])
        )

    def ecu_reset(self) -> bytes:
        """ECU'yu yeniden başlat (adaptasyon sıfırlama sonrası)."""
        return self._send_raw(self.SVC_ECU_RESET, bytes([0x01]))
