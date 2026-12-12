from collections.abc import Callable

from exceptions.custom_exceptions import (
    DataPersistenceError,
    ECommerceError,
    InsufficientStockError,
    PaymentFailedError,
)
from models.base import PaymentGateway
from models.domain import (
    CreditCardPayment,
    Customer,
    EWalletPayment,
    Order,
    Product,
    format_rupiah,
)
from models.services import StoreService
from storage.persistence import JsonStorage

MENU = """
========== TOKO ONLINE ==========
1. Lihat daftar produk
2. Tambah produk
3. Tambah produk diskon
4. Lihat pelanggan
5. Daftarkan pelanggan4
6. Checkout pesanan
7. Riwayat pesanan
8. Demo penanganan eksepsi
0. Simpan & keluar
================================="""


# ---------------- Helper input ----------------
def input_int(prompt: str) -> int:
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("  ! Masukkan bilangan bulat.")


def input_float(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt).replace(".", "").replace(",", "."))
        except ValueError:
            print("  ! Masukkan angka (contoh: 150000).")


# ---------------- Menu ----------------
def show_products(service: StoreService) -> None:
    print("\nDAFTAR PRODUK")
    for product in service.products:
        print(" ", product)


def add_product(service: StoreService) -> None:
    name = input("Nama produk : ")
    price = input_float("Harga       : ")
    stock = input_int("Stok        : ")
    product = Product(service.new_product_id(), name, price, stock)
    service.add_product(product)
    print(f"Produk ditambahkan -> {product}")


def add_discounted_product(service: StoreService) -> None:
    name = input("Nama produk : ")
    price = input_float("Harga normal: ")
    stock = input_int("Stok        : ")
    discount = input_float("Diskon (%)  : ")
    product = Product.create_discounted_product(
        service.new_product_id(), name, price, stock, discount)
    service.add_product(product)
    print(f"Produk diskon ditambahkan -> {product}")


def show_customers(service: StoreService) -> None:
    print("\nDAFTAR PELANGGAN")
    for customer in service.customers:
        print(" ", customer)


def register_customer(service: StoreService) -> None:
    name = input("Nama  : ")
    email = input("Email : ")
    customer = Customer(service.new_customer_id(), name, email)
    service.register_customer(customer)
    print(f"Pelanggan terdaftar -> {customer}")


def choose_payment() -> PaymentGateway:
    print("Metode pembayaran: 1. Kartu Kredit   2. E-Wallet")
    choice = input("Pilih: ").strip()
    if choice == "1":
        card_number = input("Nomor kartu (16 digit): ")
        limit = input_float("Limit kredit tersisa  : ")
        return CreditCardPayment(card_number, limit)
    if choice == "2":
        wallet = input("Nama e-wallet (mis. GoPay): ").strip() or "Digital"
        balance = input_float("Saldo: ")
        return EWalletPayment(wallet, balance)
    raise ECommerceError("Metode pembayaran tidak dikenal.")


def print_receipt(order: Order) -> None:
    print("\n========== STRUK PEMBELIAN ==========")
    print(f"No. Pesanan : {order.order_id}")
    print(f"Pelanggan   : {order.customer.name}")
    for item in order.items:
        print(f"  {item.product_name} x{item.quantity}"
              f"  = {format_rupiah(item.subtotal)}")
    print(f"Subtotal    : {format_rupiah(order.subtotal)}")
    print(f"PPN 11%     : {format_rupiah(order.tax)}")
    print(f"TOTAL       : {format_rupiah(order.total)}")
    print(f"Status      : {order.status}")
    print("=====================================")


def checkout(service: StoreService) -> None:
    show_customers(service)
    customer_id = input("ID pelanggan: ")
    show_products(service)
    print("Masukkan barang (kosongkan ID produk untuk selesai).")
    cart: list[tuple[str, int]] = []
    while product_id := input("  ID produk: ").strip():
        cart.append((product_id, input_int("  Jumlah   : ")))

    try:
        payment = choose_payment()
        order = service.checkout(customer_id, cart, payment)
    except InsufficientStockError as error:
        print(f"\n[STOK KURANG] {error}")
    except PaymentFailedError as error:
        print(f"\n[PEMBAYARAN GAGAL] {error}")
    except ECommerceError as error:
        print(f"\n[ERROR] {error}")
    else:
        print_receipt(order)
    finally:
        print("Proses checkout selesai.")


def show_orders(service: StoreService) -> None:
    if not service.orders:
        print("Belum ada pesanan.")
        return
    print("\nRIWAYAT PESANAN")
    for order in service.orders:
        print(f"  {order['order_id']} | {order['created_at']} | "
              f"{order['customer_name']:<15} | "
              f"{format_rupiah(order['total']):>14} | {order['status']}")


def demo_exceptions(service: StoreService) -> None:
    """Simulasi berbagai kesalahan untuk presentasi."""
    sample = Product("PX", "Produk Contoh", 10_000, 3)
    scenarios: list[tuple[str, Callable[[], object]]] = [
        ("Membuat objek dari kelas abstrak", lambda: PaymentGateway("X")),
        ("Membuat produk dengan harga negatif",
         lambda: Product("PY", "Uji", -5_000, 1)),
        ("Mengubah stok menjadi negatif lewat setter",
         lambda: setattr(sample, "stock", -1)),
        ("Mengakses atribut private secara langsung", lambda: sample.__price),
        ("Mengurangi stok melebihi persediaan",
         lambda: sample.reduce_stock(10)),
        ("Diskon tidak masuk akal (150%)",
         lambda: Product.create_discounted_product(
             "PZ", "Uji", 1_000, 1, 150)),
        ("Nomor kartu kredit tidak valid",
         lambda: CreditCardPayment("1234", 1_000_000)),
        ("Email pelanggan tidak valid",
         lambda: Customer("CX", "Budi", "budi-at-mail")),
        ("Mencari produk yang tidak ada",
         lambda: service.find_product("P999")),
    ]
    print("\nDEMO PENANGANAN EKSEPSI")
    for number, (label, action) in enumerate(scenarios, start=1):
        try:
            action()
        except (ECommerceError, TypeError, AttributeError) as error:
            print(f" {number}. {label}\n"
                  f"    -> {type(error).__name__}: {error}")
        else:
            print(f" {number}. {label}\n    -> (tidak ada eksepsi)")
    print("Akses lewat name mangling: sample._Product__price =",
          sample._Product__price)
    print("Aplikasi tetap berjalan normal setelah semua error di atas.")


def main() -> None:
    service = StoreService(JsonStorage())
    try:
        service.load()
    except DataPersistenceError as error:
        print(f"Gagal memuat data: {error}")
        return

    actions: dict[str, Callable[[StoreService], None]] = {
        "1": show_products, "2": add_product, "3": add_discounted_product,
        "4": show_customers, "5": register_customer, "6": checkout,
        "7": show_orders, "8": demo_exceptions,
    }
    while True:
        print(MENU)
        choice = input("Pilih menu: ").strip()
        if choice == "0":
            service.save()
            print("Data tersimpan. Sampai jumpa!")
            break
        action = actions.get(choice)
        if action is None:
            print("Menu tidak dikenal.")
            continue
        try:
            action(service)
        except ECommerceError as error:
            print(f"[ERROR] {error}")


if __name__ == "__main__":
    main()
