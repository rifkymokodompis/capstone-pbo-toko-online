"""Service layer: logika bisnis yang mengoordinasikan objek-objek domain."""
from typing import Any

from exceptions.custom_exceptions import (
    CustomerNotFoundError,
    DataPersistenceError,
    ECommerceError,
    InvalidValueError,
    PaymentFailedError,
    ProductNotFoundError,
)
from models.base import PaymentGateway
from models.domain import Customer, Order, Product, format_rupiah
from storage.persistence import JsonStorage


class StoreService:
    """Mengelola produk, pelanggan, dan alur checkout toko."""

    def __init__(self, storage: JsonStorage) -> None:
        self.__storage = storage  # aggregation: storage dibuat di luar
        self.__products: dict[str, Product] = {}
        self.__customers: dict[str, Customer] = {}
        self.__orders: list[dict[str, Any]] = []

    # ---------------- Persistensi ----------------
    def load(self) -> None:
        data = self.__storage.load()
        try:
            self.__products = {p["product_id"]: Product.from_dict(p)
                               for p in data["products"]}
            self.__customers = {c["customer_id"]: Customer.from_dict(c)
                                for c in data["customers"]}
        except (KeyError, InvalidValueError) as error:
            raise DataPersistenceError(
                f"Isi berkas data tidak valid: {error}") from error
        self.__orders = list(data["orders"])
        if not self.__products:
            self._seed_sample_data()
            self.save()

    def save(self) -> None:
        self.__storage.save({
            "products": [p.to_dict() for p in self.__products.values()],
            "customers": [c.to_dict() for c in self.__customers.values()],
            "orders": self.__orders,
        })

    def _seed_sample_data(self) -> None:
        """Data contoh untuk run pertama."""
        for product in (
            Product("P001", "Laptop 14 inci", 8_500_000, 5),
            Product("P002", "Mouse Wireless", 150_000, 20),
            Product("P003", "Keyboard Mekanik", 650_000, 10),
            Product.create_discounted_product("P004", "Headset Gaming",
                                              400_000, 8, 20),
        ):
            self.__products[product.product_id] = product
        for customer in (
            Customer("C001", "Andi Wijaya", "andi@mail.com"),
            Customer("C002", "Sinta Rahma", "sinta@mail.com"),
        ):
            self.__customers[customer.customer_id] = customer

    # ---------------- Akses data ----------------
    @property
    def products(self) -> list[Product]:
        return list(self.__products.values())

    @property
    def customers(self) -> list[Customer]:
        return list(self.__customers.values())

    @property
    def orders(self) -> list[dict[str, Any]]:
        return list(self.__orders)

    @staticmethod
    def _generate_id(prefix: str, existing: set[str], width: int = 3) -> str:
        number = 1
        while f"{prefix}{number:0{width}d}" in existing:
            number += 1
        return f"{prefix}{number:0{width}d}"

    def new_product_id(self) -> str:
        return self._generate_id("P", set(self.__products))

    def new_customer_id(self) -> str:
        return self._generate_id("C", set(self.__customers))

    def find_product(self, product_id: str) -> Product:
        try:
            return self.__products[product_id.strip().upper()]
        except KeyError:
            raise ProductNotFoundError(
                f"Produk dengan ID '{product_id}' tidak ditemukan.") from None

    def find_customer(self, customer_id: str) -> Customer:
        try:
            return self.__customers[customer_id.strip().upper()]
        except KeyError:
            raise CustomerNotFoundError(
                f"Pelanggan dengan ID '{customer_id}' "
                "tidak ditemukan.") from None

    def add_product(self, product: Product) -> None:
        if product.product_id in self.__products:
            raise InvalidValueError(
                f"ID produk {product.product_id} sudah dipakai.")
        self.__products[product.product_id] = product
        self.save()

    def register_customer(self, customer: Customer) -> None:
        if customer.customer_id in self.__customers:
            raise InvalidValueError(
                f"ID pelanggan {customer.customer_id} sudah dipakai.")
        self.__customers[customer.customer_id] = customer
        self.save()

    # ---------------- Alur bisnis utama ----------------
    def checkout(self, customer_id: str, cart: list[tuple[str, int]],
                 payment: PaymentGateway) -> Order:
        """Buat pesanan, proses pembayaran, kurangi stok, lalu simpan."""
        customer = self.find_customer(customer_id)
        order_ids = {o["order_id"] for o in self.__orders}
        order = Order(self._generate_id("ORD-", order_ids, width=4), customer)
        try:
            if not cart:
                raise InvalidValueError("Keranjang belanja kosong.")
            for product_id, quantity in cart:
                order.add_item(self.find_product(product_id), quantity)
            if not payment.process_payment(order.total):
                raise PaymentFailedError(
                    f"{payment.provider_name} menolak pembayaran "
                    f"{format_rupiah(order.total)} (saldo/limit tidak cukup).")
        except ECommerceError:
            order.mark_failed()
            raise                      # diteruskan ke main.py
        else:                          # hanya jalan jika TIDAK ada eksepsi
            for item in order.items:
                self.find_product(item.product_id).reduce_stock(item.quantity)
            order.mark_paid()
        finally:                       # selalu jalan: catat & simpan
            self.__orders.append(order.to_dict())
            self.save()
        return order
