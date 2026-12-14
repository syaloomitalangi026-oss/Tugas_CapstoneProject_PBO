"""Hirarki Custom Exception untuk Smart Academic & Course Management System.

Struktur pewarisan (bertingkat):

    Exception
    └── AcademicError                  <- induk semua eksepsi aplikasi
        ├── ValidationError            <- data yang dimasukkan tidak valid
        │   ├── InvalidNIMError
        │   ├── InvalidScoreError      (nilai di luar 0.00 - 4.00)
        │   ├── InvalidGPAError        (IPK di luar 0.00 - 4.00)
        │   └── InvalidDataError       (data umum: nama kosong, SKS <= 0, dll.)
        ├── BusinessRuleError          <- melanggar aturan bisnis akademik
        │   ├── CourseFullError
        │   ├── DuplicateDataError
        │   └── NotEnrolledError
        ├── DataNotFoundError
        └── PersistenceError           <- gagal baca/tulis berkas
"""


class AcademicError(Exception):
    """Induk semua eksepsi di aplikasi ini."""


# ---------- Kesalahan validasi ----------
class ValidationError(AcademicError):
    """Data yang dimasukkan tidak memenuhi aturan."""


class InvalidNIMError(ValidationError):
    """Format NIM salah."""


class InvalidScoreError(ValidationError):
    """Nilai angka berada di luar rentang 0.00 - 4.00."""


class InvalidGPAError(ValidationError):
    """IPK berada di luar rentang 0.00 - 4.00."""


class InvalidDataError(ValidationError):
    """Data umum tidak valid (nama kosong, SKS negatif, JSON rusak, dll.)."""


# ---------- Kesalahan aturan bisnis ----------
class BusinessRuleError(AcademicError):
    """Operasi melanggar aturan bisnis."""


class CourseFullError(BusinessRuleError):
    """Kuota mata kuliah sudah penuh."""


class DuplicateDataError(BusinessRuleError):
    """Data dengan ID yang sama sudah ada."""


class NotEnrolledError(BusinessRuleError):
    """Mahasiswa belum terdaftar pada mata kuliah tersebut."""


# ---------- Lainnya ----------
class DataNotFoundError(AcademicError):
    """Data yang dicari tidak ditemukan."""


class PersistenceError(AcademicError):
    """Gagal membaca atau menyimpan berkas data."""
