# Capstone Project PBO (CSP2171) - E-Commerce Inventory & Order Processing System

Aplikasi toko online berbasis Python 3.12 untuk tugas akhir mata kuliah Pemrograman Berorientasi Objek, Teknik Informatika, Universitas Sam Ratulangi. Mencakup manajemen produk dan pelanggan, checkout dengan pembayaran kartu kredit atau e-wallet, riwayat pesanan, dan penyimpanan data ke JSON.

## Pembuat

- **Moh Rifky Mokodompis (250211060131)**: seluruh modul (`models/`, `exceptions/`, `storage/`, `main.py`)

## Cara Menjalankan

Pastikan Python 3.12 atau lebih baru sudah terpasang, lalu jalankan di folder proyek:

```
python main.py
```

Data contoh dibuat otomatis dan disimpan di `data/app_data.json`.

## Struktur Folder

```
capstone_project/
├── models/
│   ├── __init__.py
│   ├── base.py        (PaymentGateway: kelas abstrak)
│   ├── domain.py      (Product, Customer, Order, OrderItem, CreditCardPayment, EWalletPayment)
│   └── services.py    (StoreService: logika bisnis dan checkout)
├── exceptions/
│   ├── __init__.py
│   └── custom_exceptions.py
├── storage/
│   ├── __init__.py
│   └── persistence.py (JsonStorage dengan pathlib)
├── data/
│   └── app_data.json
└── main.py
```

## Penerapan Konsep PBO

| Konsep | Lokasi |
|---|---|
| Abstraksi (ABC, @abstractmethod) | `models/base.py` : `PaymentGateway.process_payment` |
| Pewarisan + super().__init__() | `CreditCardPayment`, `EWalletPayment` |
| Composition | `Order.add_item()` membuat `OrderItem` |
| Aggregation | `Order` menerima `Customer` dan `Product` dari luar |
| Enkapsulasi | `Product.__price`, `Product.__stock` dengan setter tervalidasi |
| Class method | `create_discounted_product()`, `from_dict()` |
| Static method | `calculate_tax()`, `validate_card_number()`, `validate_email()` |
| Custom exception | `ECommerceError` dan turunannya |
| try-except-else-finally | `StoreService.checkout()` |
| Persistensi | `JsonStorage` (json + pathlib.Path) |
| Type hints | Seluruh parameter dan return value |

## Demo Video

- Link video demo: (tempel link YouTube / Google Drive di sini)
