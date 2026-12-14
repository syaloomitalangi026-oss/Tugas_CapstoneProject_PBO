"""Kelas induk abstrak (kontrak) untuk semua pengguna sistem."""

from abc import ABC, abstractmethod

from exceptions.custom_exceptions import InvalidDataError


class User(ABC):
    """Kelas abstrak pengguna.

    Kelas anak WAJIB meng-override `get_role_permissions()`.
    Jika tidak, Python akan menolak pembuatan objeknya (TypeError).
    """

    def __init__(self, user_id: str, name: str) -> None:
        self._user_id: str = user_id
        self._name: str = ""
        self.name = name  # lewat setter agar divalidasi

    # --- Getter & Setter nama ---
    @property
    def user_id(self) -> str:
        return self._user_id

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise InvalidDataError("Nama tidak boleh kosong.")
        self._name = value.strip()

    # --- Kontrak yang harus diisi kelas anak ---
    @abstractmethod
    def get_role_permissions(self) -> list[str]:
        """Mengembalikan daftar hak akses sesuai peran pengguna."""

    def __str__(self) -> str:
        return f"{self._user_id} - {self._name}"
