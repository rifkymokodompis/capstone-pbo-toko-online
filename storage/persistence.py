"""Pembaca/penulis berkas JSON menggunakan pathlib.Path dan json."""
import json
from pathlib import Path
from typing import Any

from exceptions.custom_exceptions import DataPersistenceError

DEFAULT_DATA_FILE: Path = (Path(__file__).resolve().parent.parent
                           / "data" / "app_data.json")
DATA_KEYS: tuple[str, ...] = ("products", "customers", "orders")


class JsonStorage:
    """Menyimpan dan memuat status aplikasi ke/dari berkas JSON."""

    def __init__(self, file_path: Path = DEFAULT_DATA_FILE) -> None:
        self.__file_path = Path(file_path)

    @property
    def file_path(self) -> Path:
        return self.__file_path

    def load(self) -> dict[str, Any]:
        if not self.__file_path.exists():
            return {key: [] for key in DATA_KEYS}
        try:
            with self.__file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            raise DataPersistenceError(
                f"Berkas {self.__file_path.name} rusak: {error}") from error
        for key in DATA_KEYS:
            data.setdefault(key, [])
        return data

    def save(self, data: dict[str, Any]) -> None:
        try:
            self.__file_path.parent.mkdir(parents=True, exist_ok=True)
            with self.__file_path.open("w", encoding="utf-8") as file:
                json.dump(data, file, indent=2, ensure_ascii=False)
        except OSError as error:
            raise DataPersistenceError(
                f"Gagal menyimpan data: {error}") from error
