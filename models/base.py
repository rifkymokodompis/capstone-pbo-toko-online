"""Kelas induk abstrak (kontrak) untuk sistem pembayaran."""
from abc import ABC, abstractmethod

from exceptions.custom_exceptions import InvalidValueError


class PaymentGateway(ABC):
    """Kelas induk abstrak: kontrak untuk semua metode pembayaran."""

    def __init__(self, provider_name: str) -> None:
        self._provider_name = provider_name

    @property
    def provider_name(self) -> str:
        return self._provider_name

    @staticmethod
    def _validate_amount(amount: float) -> None:
        """Validasi bersama untuk semua kelas anak: jumlah harus positif."""
        if amount <= 0:
            raise InvalidValueError("Jumlah pembayaran harus lebih dari 0.")

    @abstractmethod
    def process_payment(self, amount: float) -> bool:
        """Proses pembayaran; True jika berhasil. Wajib di-override."""
