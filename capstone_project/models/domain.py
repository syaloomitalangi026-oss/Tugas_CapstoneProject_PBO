"""Kelas-kelas konkret: Student, Lecturer, Course, SyllabusModule, CourseEnrollment.

Ringkasan konsep PBO di file ini:
- Inheritance    : Student & Lecturer mewarisi User (super().__init__)
- Composition    : Course MEMBUAT objek SyllabusModule sendiri
- Aggregation    : CourseEnrollment MENERIMA objek Student, Course, Lecturer
- Enkapsulasi    : __gpa dan __score (private + getter/setter tervalidasi)
- @classmethod   : Student.from_json_string()
- @staticmethod  : Student.validate_nim(), CourseEnrollment.score_to_letter()
"""

import json
import re
from typing import Optional

from exceptions.custom_exceptions import (
    InvalidDataError,
    InvalidGPAError,
    InvalidNIMError,
    InvalidScoreError,
)
from models.base import User

MIN_POINT = 0.00
MAX_POINT = 4.00


def _is_number(value: object) -> bool:
    """True jika value berupa angka (bool tidak dianggap angka)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# =====================================================================
# KELAS ANAK (INHERITANCE)
# =====================================================================
class Student(User):
    """Mahasiswa. NIM menjadi user_id."""

    # Format NIM: 8 sampai 12 digit angka
    _NIM_PATTERN = re.compile(r"^\d{8,12}$")

    def __init__(self, nim: str, name: str, gpa: float = 0.0) -> None:
        if not Student.validate_nim(nim):
            raise InvalidNIMError(
                f"NIM '{nim}' tidak valid. NIM harus 8-12 digit angka."
            )
        super().__init__(user_id=nim, name=name)  # delegasi ke kelas induk
        self.__gpa: float = 0.0                   # atribut private
        self.gpa = gpa                            # lewat setter (divalidasi)

    # --- Getter & Setter IPK ---
    @property
    def gpa(self) -> float:
        return self.__gpa

    @gpa.setter
    def gpa(self, value: float) -> None:
        if not _is_number(value) or not MIN_POINT <= value <= MAX_POINT:
            raise InvalidGPAError(
                f"IPK harus berada di antara {MIN_POINT:.2f} dan {MAX_POINT:.2f}, "
                f"bukan '{value}'."
            )
        self.__gpa = round(float(value), 2)

    @property
    def nim(self) -> str:
        return self.user_id

    # --- Override metode abstrak ---
    def get_role_permissions(self) -> list[str]:
        return ["lihat_nilai", "daftar_mata_kuliah", "lihat_transkrip"]

    # --- Static method: fungsi utilitas mandiri ---
    @staticmethod
    def validate_nim(nim: str) -> bool:
        """Memeriksa format NIM tanpa perlu membuat objek Student."""
        return isinstance(nim, str) and bool(Student._NIM_PATTERN.match(nim))

    # --- Class method: alternative constructor ---
    @classmethod
    def from_json_string(cls, json_text: str) -> "Student":
        """Membuat Student dari string JSON, mis.
        '{"nim": "210211060001", "name": "Budi", "gpa": 3.5}'
        """
        try:
            data = json.loads(json_text)
            return cls(data["nim"], data["name"], data.get("gpa", 0.0))
        except json.JSONDecodeError as err:
            raise InvalidDataError(f"String JSON tidak valid: {err}") from err
        except (KeyError, TypeError, AttributeError) as err:
            raise InvalidDataError(
                "JSON Student harus memuat kunci 'nim' dan 'name'."
            ) from err

    # --- Serialisasi ---
    def to_dict(self) -> dict:
        return {"nim": self.nim, "name": self.name, "gpa": self.gpa}

    @classmethod
    def from_dict(cls, data: dict) -> "Student":
        return cls(data["nim"], data["name"], data.get("gpa", 0.0))


class Lecturer(User):
    """Dosen. NIDN menjadi user_id."""

    def __init__(self, nidn: str, name: str, department: str) -> None:
        super().__init__(user_id=nidn, name=name)
        self.department: str = department

    @property
    def nidn(self) -> str:
        return self.user_id

    def get_role_permissions(self) -> list[str]:
        return ["input_nilai", "kelola_mata_kuliah", "lihat_nilai"]

    def to_dict(self) -> dict:
        return {"nidn": self.nidn, "name": self.name, "department": self.department}

    @classmethod
    def from_dict(cls, data: dict) -> "Lecturer":
        return cls(data["nidn"], data["name"], data["department"])


# =====================================================================
# COMPOSITION: Course "memiliki" SyllabusModule
# =====================================================================
class SyllabusModule:
    """Satu bab/modul silabus. Hidup dan mati bersama Course-nya."""

    def __init__(self, order: int, title: str) -> None:
        self.order = order
        self.title = title

    def __str__(self) -> str:
        return f"Modul {self.order}: {self.title}"


class Course:
    """Mata kuliah.

    COMPOSITION: objek SyllabusModule dibuat DI DALAM Course
    (lihat `add_module`). Pemanggil hanya memberi judul (string),
    bukan objek modulnya. Jika Course dihapus, modulnya ikut hilang.
    """

    def __init__(
        self,
        code: str,
        name: str,
        credits: int,
        capacity: int = 40,
        module_titles: Optional[list[str]] = None,
    ) -> None:
        if not isinstance(code, str) or not code.strip():
            raise InvalidDataError("Kode mata kuliah tidak boleh kosong.")
        if not isinstance(name, str) or not name.strip():
            raise InvalidDataError("Nama mata kuliah tidak boleh kosong.")
        if not isinstance(credits, int) or credits <= 0:
            raise InvalidDataError("SKS harus bilangan bulat positif.")
        if not isinstance(capacity, int) or capacity <= 0:
            raise InvalidDataError("Kuota harus bilangan bulat positif.")

        self.code = code.strip().upper()
        self.name = name.strip()
        self.credits = credits
        self.capacity = capacity
        self._modules: list[SyllabusModule] = []   # dikelola internal
        for title in module_titles or []:
            self.add_module(title)

    def add_module(self, title: str) -> SyllabusModule:
        """Membuat SyllabusModule baru di dalam Course (composition)."""
        if not isinstance(title, str) or not title.strip():
            raise InvalidDataError("Judul modul tidak boleh kosong.")
        module = SyllabusModule(len(self._modules) + 1, title.strip())
        self._modules.append(module)
        return module

    @property
    def modules(self) -> tuple[SyllabusModule, ...]:
        """Tuple (read-only) supaya daftar asli tidak diubah dari luar."""
        return tuple(self._modules)

    def __str__(self) -> str:
        return f"{self.code} - {self.name} ({self.credits} SKS)"

    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "name": self.name,
            "credits": self.credits,
            "capacity": self.capacity,
            "modules": [m.title for m in self._modules],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Course":
        return cls(
            data["code"], data["name"], data["credits"],
            data.get("capacity", 40), data.get("modules", []),
        )


# =====================================================================
# AGGREGATION: CourseEnrollment "merujuk" objek yang sudah ada
# =====================================================================
class CourseEnrollment:
    """Pendaftaran mahasiswa ke mata kuliah.

    AGGREGATION: Student, Course, dan Lecturer dibuat DI LUAR kelas ini
    lalu dilewatkan lewat parameter. Jika enrollment dihapus, ketiga
    objek tersebut tetap ada.
    """

    def __init__(self, student: Student, course: Course, lecturer: Lecturer) -> None:
        self.student = student
        self.course = course
        self.lecturer = lecturer
        self.__score: Optional[float] = None   # belum dinilai

    # --- Getter & Setter nilai ---
    @property
    def score(self) -> Optional[float]:
        return self.__score

    @score.setter
    def score(self, value: float) -> None:
        if not _is_number(value) or not MIN_POINT <= value <= MAX_POINT:
            raise InvalidScoreError(
                f"Nilai harus berada di antara {MIN_POINT:.2f} dan "
                f"{MAX_POINT:.2f}, bukan '{value}'."
            )
        self.__score = round(float(value), 2)

    @property
    def letter(self) -> str:
        return "-" if self.__score is None else self.score_to_letter(self.__score)

    @staticmethod
    def score_to_letter(score: float) -> str:
        """Konversi skala 0-4 ke huruf mutu."""
        if score >= 3.5:
            return "A"
        if score >= 3.0:
            return "B"
        if score >= 2.0:
            return "C"
        if score >= 1.0:
            return "D"
        return "E"

    def to_dict(self) -> dict:
        return {
            "nim": self.student.nim,
            "course_code": self.course.code,
            "nidn": self.lecturer.nidn,
            "score": self.score,
        }
