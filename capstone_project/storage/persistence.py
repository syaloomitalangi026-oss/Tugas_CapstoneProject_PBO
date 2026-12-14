"""Penyimpanan status aplikasi ke berkas JSON memakai pathlib.Path dan json."""

import json
from pathlib import Path

from exceptions.custom_exceptions import PersistenceError

# Lokasi bawaan: <folder proyek>/data/app_data.json
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "app_data.json"


class JsonStorage:
    """Membaca dan menulis dictionary ke berkas JSON."""

    def __init__(self, file_path: Path = DEFAULT_PATH) -> None:
        self.__path = Path(file_path)

    @property
    def path(self) -> Path:
        return self.__path

    def save(self, data: dict) -> None:
        try:
            self.__path.parent.mkdir(parents=True, exist_ok=True)
            text = json.dumps(data, indent=2, ensure_ascii=False)
            self.__path.write_text(text, encoding="utf-8")
        except (OSError, TypeError) as err:
            raise PersistenceError(f"Gagal menyimpan data: {err}") from err

    def load(self) -> dict:
        """Mengembalikan {} jika berkas belum ada (kondisi normal saat pertama jalan)."""
        try:
            text = self.__path.read_text(encoding="utf-8")
            data = json.loads(text)
        except FileNotFoundError:
            return {}
        except json.JSONDecodeError as err:
            raise PersistenceError(f"Isi berkas JSON rusak: {err}") from err
        except OSError as err:
            raise PersistenceError(f"Gagal membaca data: {err}") from err
        else:
            return data
