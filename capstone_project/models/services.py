"""Service layer: logika bisnis yang mengoordinasikan interaksi antar-objek."""

from typing import Optional

from exceptions.custom_exceptions import (
    CourseFullError,
    DataNotFoundError,
    DuplicateDataError,
    NotEnrolledError,
)
from models.domain import Course, CourseEnrollment, Lecturer, Student


class AcademicService:
    """Menyimpan semua data di memori dan menjalankan aturan bisnis."""

    def __init__(self) -> None:
        self._students: dict[str, Student] = {}
        self._lecturers: dict[str, Lecturer] = {}
        self._courses: dict[str, Course] = {}
        self._enrollments: list[CourseEnrollment] = []

    # ---------- Pendaftaran data master ----------
    def add_student(self, student: Student) -> None:
        if student.nim in self._students:
            raise DuplicateDataError(f"Mahasiswa dengan NIM {student.nim} sudah ada.")
        self._students[student.nim] = student

    def add_lecturer(self, lecturer: Lecturer) -> None:
        if lecturer.nidn in self._lecturers:
            raise DuplicateDataError(f"Dosen dengan NIDN {lecturer.nidn} sudah ada.")
        self._lecturers[lecturer.nidn] = lecturer

    def add_course(self, course: Course) -> None:
        if course.code in self._courses:
            raise DuplicateDataError(f"Mata kuliah {course.code} sudah ada.")
        self._courses[course.code] = course

    # ---------- Pencarian ----------
    def get_student(self, nim: str) -> Student:
        if nim not in self._students:
            raise DataNotFoundError(f"Mahasiswa dengan NIM {nim} tidak ditemukan.")
        return self._students[nim]

    def get_lecturer(self, nidn: str) -> Lecturer:
        if nidn not in self._lecturers:
            raise DataNotFoundError(f"Dosen dengan NIDN {nidn} tidak ditemukan.")
        return self._lecturers[nidn]

    def get_course(self, code: str) -> Course:
        key = code.strip().upper()
        if key not in self._courses:
            raise DataNotFoundError(f"Mata kuliah {key} tidak ditemukan.")
        return self._courses[key]

    def find_enrollment(self, nim: str, course_code: str) -> Optional[CourseEnrollment]:
        code = course_code.strip().upper()
        for enr in self._enrollments:
            if enr.student.nim == nim and enr.course.code == code:
                return enr
        return None

    # ---------- Alur bisnis utama ----------
    def enroll(self, nim: str, course_code: str, nidn: str) -> CourseEnrollment:
        """Mendaftarkan mahasiswa ke mata kuliah (aturan: tidak duplikat, kuota)."""
        student = self.get_student(nim)
        course = self.get_course(course_code)
        lecturer = self.get_lecturer(nidn)

        if self.find_enrollment(nim, course.code):
            raise DuplicateDataError(
                f"{student.name} sudah terdaftar di {course.code}."
            )
        if self.count_enrolled(course.code) >= course.capacity:
            raise CourseFullError(
                f"Kuota {course.code} penuh ({course.capacity} mahasiswa)."
            )

        enrollment = CourseEnrollment(student, course, lecturer)  # aggregation
        self._enrollments.append(enrollment)
        return enrollment

    def give_score(self, nim: str, course_code: str, score: float) -> float:
        """Memberi nilai, lalu memperbarui IPK mahasiswa. Mengembalikan IPK baru."""
        enrollment = self.find_enrollment(nim, course_code)
        if enrollment is None:
            raise NotEnrolledError(
                f"Mahasiswa {nim} belum terdaftar di {course_code.upper()}."
            )
        enrollment.score = score          # setter memvalidasi 0.00 - 4.00
        return self.update_gpa(nim)

    def update_gpa(self, nim: str) -> float:
        """IPK = jumlah(nilai x SKS) / jumlah(SKS), hanya untuk MK yang sudah dinilai."""
        student = self.get_student(nim)
        total_points = 0.0
        total_credits = 0
        for enr in self._enrollments:
            if enr.student.nim == nim and enr.score is not None:
                total_points += enr.score * enr.course.credits
                total_credits += enr.course.credits
        student.gpa = total_points / total_credits if total_credits else 0.0
        return student.gpa

    # ---------- Laporan ----------
    def count_enrolled(self, course_code: str) -> int:
        code = course_code.strip().upper()
        return sum(1 for e in self._enrollments if e.course.code == code)

    def get_transcript(self, nim: str) -> list[str]:
        student = self.get_student(nim)
        lines = [
            f"TRANSKRIP: {student}",
            f"Hak akses : {', '.join(student.get_role_permissions())}",
            "-" * 56,
        ]
        mine = [e for e in self._enrollments if e.student.nim == nim]
        if not mine:
            lines.append("(belum mengambil mata kuliah)")
        for e in mine:
            score = "belum dinilai" if e.score is None else f"{e.score:.2f} ({e.letter})"
            lines.append(f"{e.course.code:<8} {e.course.name:<26} {e.course.credits} SKS  {score}")
        lines += ["-" * 56, f"IPK: {student.gpa:.2f}"]
        return lines

    @property
    def students(self) -> list[Student]:
        return list(self._students.values())

    @property
    def lecturers(self) -> list[Lecturer]:
        return list(self._lecturers.values())

    @property
    def courses(self) -> list[Course]:
        return list(self._courses.values())

    @property
    def enrollments(self) -> list[CourseEnrollment]:
        return list(self._enrollments)

    # ---------- Serialisasi seluruh status ----------
    def to_dict(self) -> dict:
        return {
            "students": [s.to_dict() for s in self._students.values()],
            "lecturers": [lec.to_dict() for lec in self._lecturers.values()],
            "courses": [c.to_dict() for c in self._courses.values()],
            "enrollments": [e.to_dict() for e in self._enrollments],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "AcademicService":
        service = cls()
        for item in data.get("students", []):
            service.add_student(Student.from_dict(item))
        for item in data.get("lecturers", []):
            service.add_lecturer(Lecturer.from_dict(item))
        for item in data.get("courses", []):
            service.add_course(Course.from_dict(item))
        for item in data.get("enrollments", []):
            enr = service.enroll(item["nim"], item["course_code"], item["nidn"])
            if item.get("score") is not None:
                enr.score = item["score"]
        return service
