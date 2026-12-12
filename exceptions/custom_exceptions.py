"""Hierarki eksepsi kustom aplikasi Toko Online."""


class ECommerceError(Exception):
    """Induk semua eksepsi di aplikasi ini."""


class InvalidValueError(ECommerceError):
    """Nilai tidak valid, misalnya harga atau stok negatif."""


class InsufficientStockError(ECommerceError):
    """Stok produk tidak mencukupi."""

    def __init__(self, product_name: str, requested: int,
                 available: int) -> None:
        super().__init__(
            f"Stok '{product_name}' tidak cukup: diminta {requested}, "
            f"tersedia {available}."
        )
        self.product_name = product_name
        self.requested = requested
        self.available = available


class PaymentFailedError(ECommerceError):
    """Pembayaran gagal diproses."""


class ProductNotFoundError(ECommerceError):
    """Produk tidak ditemukan."""


class CustomerNotFoundError(ECommerceError):
    """Pelanggan tidak ditemukan."""


class DataPersistenceError(ECommerceError):
    """Gagal membaca atau menulis berkas data."""
