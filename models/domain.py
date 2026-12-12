"""Kelas-kelas konkret domain E-Commerce.

- PEWARISAN   : CreditCardPayment & EWalletPayment (anak PaymentGateway)
- COMPOSITION : Order membuat dan memiliki OrderItem
- AGGREGATION : Order memegang referensi Customer & Product dari luar
- ENKAPSULASI : Product.__price, Product.__stock (setter tervalidasi)
- CLASS/STATIC: Product.create_discounted_product(), Product.calculate_tax()
"""
from datetime import datetime
from typing import Any, Self

from exceptions.custom_exceptions import (
    InsufficientStockError,
    InvalidValueError,
)
from models.base import PaymentGateway

TAX_RATE: float = 0.11  # PPN 11%


def ensure_non_negative(value: float, label: str) -> None:
    """Validasi bersama yang dipakai banyak setter: tolak angka negatif."""
    if value < 0:
        raise InvalidValueError(
            f"{label} tidak boleh negatif (diberikan: {value}).")


def format_rupiah(amount: float) -> str:
    """Format angka menjadi teks Rupiah, contoh: Rp1.500.000."""
    return "Rp" + f"{amount:,.0f}".replace(",", ".")


# ======================================================================
# PEWARISAN: kelas anak yang meng-override process_payment()
# ======================================================================
class CreditCardPayment(PaymentGateway):
    """Pembayaran kartu kredit; ditolak jika melebihi limit."""

    def __init__(self, card_number: str, credit_limit: float) -> None:
        super().__init__("Kartu Kredit")
        card_number = card_number.replace(" ", "")
        if not self.validate_card_number(card_number):
            raise InvalidValueError("Nomor kartu harus 16 digit angka.")
        ensure_non_negative(credit_limit, "Limit kredit")
        self.__card_number = card_number
        self.__credit_limit = credit_limit

    @staticmethod
    def validate_card_number(card_number: str) -> bool:
        """Utilitas: nomor kartu valid jika tepat 16 digit angka."""
        return card_number.isdigit() and len(card_number) == 16

    @property
    def masked_number(self) -> str:
        return f"**** **** **** {self.__card_number[-4:]}"

    @property
    def credit_limit(self) -> float:
        return self.__credit_limit

    def process_payment(self, amount: float) -> bool:
        self._validate_amount(amount)
        if amount > self.__credit_limit:
            return False
        self.__credit_limit -= amount
        return True


class EWalletPayment(PaymentGateway):
    """Pembayaran dompet digital; ditolak jika saldo kurang."""

    def __init__(self, wallet_name: str, balance: float) -> None:
        super().__init__(f"E-Wallet {wallet_name}")
        ensure_non_negative(balance, "Saldo")
        self.__balance = balance

    @property
    def balance(self) -> float:
        return self.__balance

    def process_payment(self, amount: float) -> bool:
        self._validate_amount(amount)
        if amount > self.__balance:
            return False
        self.__balance -= amount
        return True


# ======================================================================
# ENKAPSULASI + CLASS METHOD + STATIC METHOD
# ======================================================================
class Product:
    """Barang yang dijual. Harga dan stok dilindungi setter tervalidasi."""

    def __init__(self, product_id: str, name: str, price: float,
                 stock: int) -> None:
        if not name.strip():
            raise InvalidValueError("Nama produk tidak boleh kosong.")
        self.product_id = product_id
        self.name = name.strip()
        self.__price = 0.0
        self.__stock = 0
        self.price = price  # lewat setter -> otomatis tervalidasi
        self.stock = stock

    @property
    def price(self) -> float:
        return self.__price

    @price.setter
    def price(self, value: float) -> None:
        ensure_non_negative(value, "Harga")
        self.__price = float(value)

    @property
    def stock(self) -> int:
        return self.__stock

    @stock.setter
    def stock(self, value: int) -> None:
        if not isinstance(value, int):
            raise InvalidValueError("Stok harus bilangan bulat.")
        ensure_non_negative(value, "Stok")
        self.__stock = value

    def reduce_stock(self, quantity: int) -> None:
        if quantity > self.__stock:
            raise InsufficientStockError(self.name, quantity, self.__stock)
        self.__stock -= quantity

    @classmethod
    def create_discounted_product(
        cls, product_id: str, name: str, price: float, stock: int,
        discount_percent: float,
    ) -> Self:
        """Alternative constructor: membuat produk dengan harga diskon."""
        if not 0 < discount_percent < 100:
            raise InvalidValueError("Diskon harus di antara 0 dan 100 persen.")
        discounted_price = round(price * (1 - discount_percent / 100), 2)
        return cls(product_id, f"{name} (Diskon {discount_percent:g}%)",
                   discounted_price, stock)

    @staticmethod
    def calculate_tax(amount: float, rate: float = TAX_RATE) -> float:
        """Utilitas: hitung pajak standar (PPN) dari suatu nominal."""
        return round(amount * rate, 2)

    def to_dict(self) -> dict[str, Any]:
        return {"product_id": self.product_id, "name": self.name,
                "price": self.__price, "stock": self.__stock}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        return cls(data["product_id"], data["name"],
                   data["price"], data["stock"])

    def __str__(self) -> str:
        return (f"{self.product_id} | {self.name:<30} | "
                f"{format_rupiah(self.__price):>13} | stok {self.__stock}")


class Customer:
    """Pelanggan toko (dibuat di luar Order -> dipakai secara aggregation)."""

    def __init__(self, customer_id: str, name: str, email: str) -> None:
        if not name.strip():
            raise InvalidValueError("Nama pelanggan tidak boleh kosong.")
        if not self.validate_email(email):
            raise InvalidValueError(f"Format email tidak valid: '{email}'.")
        self.customer_id = customer_id
        self.name = name.strip()
        self.email = email.strip()

    @staticmethod
    def validate_email(email: str) -> bool:
        """Utilitas: cek format email (ada '@' dan domain bertitik)."""
        local, sep, domain = email.strip().partition("@")
        return bool(local) and bool(sep) and "." in domain

    def to_dict(self) -> dict[str, Any]:
        return {"customer_id": self.customer_id, "name": self.name,
                "email": self.email}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        return cls(data["customer_id"], data["name"], data["email"])

    def __str__(self) -> str:
        return f"{self.customer_id} | {self.name:<20} | {self.email}"


# ======================================================================
# COMPOSITION & AGGREGATION
# ======================================================================
class OrderItem:
    """Satu baris pesanan. Hanya dibuat oleh Order (composition)."""

    def __init__(self, product_id: str, product_name: str,
                 unit_price: float, quantity: int) -> None:
        self.product_id = product_id
        self.product_name = product_name
        self.unit_price = unit_price
        self.quantity = quantity

    @property
    def subtotal(self) -> float:
        return self.unit_price * self.quantity

    def to_dict(self) -> dict[str, Any]:
        return {"product_id": self.product_id,
                "product_name": self.product_name,
                "unit_price": self.unit_price,
                "quantity": self.quantity}


class Order:
    """Pesanan pelanggan.

    - Composition : daftar OrderItem dibuat DI DALAM Order (lewat add_item),
                    ikut hilang bila Order dihapus.
    - Aggregation : Customer dan Product dibuat DI LUAR lalu dilewatkan
                    sebagai argumen; tetap ada walau Order dihapus.
    """

    def __init__(self, order_id: str, customer: Customer) -> None:
        self.order_id = order_id
        self.customer = customer                  # AGGREGATION
        self.__products: list[Product] = []       # AGGREGATION
        self.__items: list[OrderItem] = []        # COMPOSITION
        self.__status = "PENDING"
        self.created_at = datetime.now().isoformat(timespec="seconds")

    def add_item(self, product: Product, quantity: int) -> None:
        if quantity <= 0:
            raise InvalidValueError("Jumlah barang harus lebih dari 0.")
        already = sum(item.quantity for item in self.__items
                      if item.product_id == product.product_id)
        if already + quantity > product.stock:
            raise InsufficientStockError(product.name, already + quantity,
                                         product.stock)
        self.__items.append(  # objek bagian dibuat di sini -> composition
            OrderItem(product.product_id, product.name,
                      product.price, quantity)
        )
        if product not in self.__products:
            self.__products.append(product)

    @property
    def items(self) -> tuple[OrderItem, ...]:
        return tuple(self.__items)  # salinan read-only, list asli terlindungi

    @property
    def status(self) -> str:
        return self.__status

    @property
    def subtotal(self) -> float:
        return sum(item.subtotal for item in self.__items)

    @property
    def tax(self) -> float:
        return Product.calculate_tax(self.subtotal)

    @property
    def total(self) -> float:
        return self.subtotal + self.tax

    def mark_paid(self) -> None:
        self.__status = "PAID"

    def mark_failed(self) -> None:
        self.__status = "FAILED"

    def to_dict(self) -> dict[str, Any]:
        return {
            "order_id": self.order_id,
            "created_at": self.created_at,
            "customer_id": self.customer.customer_id,
            "customer_name": self.customer.name,
            "items": [item.to_dict() for item in self.__items],
            "subtotal": self.subtotal,
            "tax": self.tax,
            "total": self.total,
            "status": self.__status,
        }
