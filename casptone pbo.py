"""Titik masuk aplikasi: menu interaktif Smart Academic & Course Management."""

from typing import Any, Callable, Optional

from exceptions.custom_exceptions import AcademicError
from models.domain import Course, Lecturer, Student
from models.services import AcademicService
from storage.persistence import JsonStorage

MENU = """
=========== SMART ACADEMIC SYSTEM ===========
 1. Daftarkan mahasiswa
 2. Tambah dosen
 3. Tambah mata kuliah (beserta modul silabus)
 4. Daftarkan mahasiswa ke mata kuliah
 5. Input nilai mahasiswa
 6. Lihat transkrip mahasiswa
 7. Lihat semua data
 8. Isi data contoh + demo simulasi error
 9. Simpan data ke JSON
 0. Simpan & keluar
=============================================="""


def run_action(action: Callable[..., Any], *args: Any) -> Optional[Any]:
    """Menjalankan satu aksi dengan penanganan eksepsi lengkap.

    try     -> jalankan aksi
    except  -> tangkap kesalahan aplikasi (pesan jelas, program tidak crash)
    else    -> hanya jalan kalau TIDAK ada error
    finally -> SELALU jalan (pembersih / pemisah tampilan)
    """
    result = None
    try:
        result = action(*args)
    except AcademicError as err:
        print(f"  [GAGAL] {type(err).__name__}: {err}")
    except ValueError:
        print("  [GAGAL] Input angka tidak valid.")
    else:
        print("  [BERHASIL]")
    finally:
        print("  " + "-" * 40)
    return result


# ---------------- Aksi-aksi menu ----------------
def add_student(service: AcademicService) -> None:
    nim = input("  NIM  : ").strip()
    name = input("  Nama : ")
    service.add_student(Student(nim, name))


def add_lecturer(service: AcademicService) -> None:
    nidn = input("  NIDN  : ").strip()
    name = input("  Nama  : ")
    dept = input("  Prodi : ")
    service.add_lecturer(Lecturer(nidn, name, dept))


def add_course(service: AcademicService) -> None:
    code = input("  Kode MK : ")
    name = input("  Nama MK : ")
    credits = int(input("  SKS     : "))
    capacity = int(input("  Kuota   : "))
    modules = input("  Modul (pisahkan koma): ").split(",")
    modules = [m for m in modules if m.strip()]
    service.add_course(Course(code, name, credits, capacity, modules))


def enroll(service: AcademicService) -> None:
    nim = input("  NIM mahasiswa : ").strip()
    code = input("  Kode MK       : ")
    nidn = input("  NIDN dosen    : ").strip()
    service.enroll(nim, code, nidn)


def give_score(service: AcademicService) -> None:
    nim = input("  NIM mahasiswa : ").strip()
    code = input("  Kode MK       : ")
    score = float(input("  Nilai (0.00 - 4.00): "))
    gpa = service.give_score(nim, code, score)
    print(f"  IPK terbaru: {gpa:.2f}")


def show_transcript(service: AcademicService) -> None:
    nim = input("  NIM mahasiswa : ").strip()
    for line in service.get_transcript(nim):
        print("  " + line)


def show_all(service: AcademicService) -> None:
    print("  MAHASISWA:")
    for s in service.students:
        print(f"   - {s}  | IPK {s.gpa:.2f}")
    print("  DOSEN:")
    for lec in service.lecturers:
        print(f"   - {lec}  | {lec.department} | akses: {lec.get_role_permissions()}")
    print("  MATA KULIAH:")
    for c in service.courses:
        print(f"   - {c} | terisi {service.count_enrolled(c.code)}/{c.capacity}")
        for m in c.modules:
            print(f"        {m}")


def save(service: AcademicService, storage: JsonStorage) -> None:
    storage.save(service.to_dict())
    print(f"  Data disimpan di: {storage.path}")


# ---------------- Data contoh + demo error ----------------
def seed_and_demo(service: AcademicService) -> None:
    print("  Mengisi data contoh...")
    for obj in (
        Lecturer("0012345678", "Dr. Maria Lumentut", "Teknik Informatika"),
        Lecturer("0087654321", "Ir. Daniel Pangemanan", "Teknik Informatika"),
    ):
        run_action(service.add_lecturer, obj)
    run_action(service.add_student, Student("210211060001", "Budi Santoso"))
    run_action(service.add_student,
               Student.from_json_string('{"nim": "210211060002", "name": "Citra Wowor"}'))
    run_action(service.add_course, Course(
        "CSP2171", "Pemrograman Berorientasi Objek", 3, 2,
        ["Class & Object", "Inheritance", "Abstraksi", "Eksepsi"]))
    run_action(service.add_course, Course(
        "CSP2101", "Basis Data", 3, 30, ["ERD", "SQL"]))

    run_action(service.enroll, "210211060001", "CSP2171", "0012345678")
    run_action(service.enroll, "210211060002", "CSP2171", "0012345678")
    run_action(service.enroll, "210211060001", "CSP2101", "0087654321")
    run_action(service.give_score, "210211060001", "CSP2171", 3.7)
    run_action(service.give_score, "210211060001", "CSP2101", 3.0)

    print("\n  --- SIMULASI ERROR (program tidak boleh crash) ---")
    print("  1) NIM salah format:")
    run_action(Student, "ABC", "Salah")
    print("  2) Nilai di luar rentang (5.0):")
    run_action(service.give_score, "210211060001", "CSP2171", 5.0)
    print("  3) Daftar dua kali:")
    run_action(service.enroll, "210211060001", "CSP2171", "0012345678")
    print("  4) Kuota penuh (kuota CSP2171 = 2):")
    run_action(service.add_student, Student("210211060003", "Dedi Karundeng"))
    run_action(service.enroll, "210211060003", "CSP2171", "0012345678")
    print("  5) Mahasiswa tidak ditemukan:")
    run_action(service.get_student, "999999999")
    print("  6) JSON rusak:")
    run_action(Student.from_json_string, "{bukan json")
    print("  7) Menginstansiasi kelas abstrak User langsung:")
    from models.base import User
    try:
        User("1", "x")  # type: ignore[abstract]
    except TypeError as err:
        print(f"  [GAGAL] TypeError: {err}")


# ---------------- Program utama ----------------
def main() -> None:
    storage = JsonStorage()
    try:
        service = AcademicService.from_dict(storage.load())
    except AcademicError as err:
        print(f"Data lama tidak bisa dimuat ({err}). Mulai dari kosong.")
        service = AcademicService()

    actions = {
        "1": add_student, "2": add_lecturer, "3": add_course,
        "4": enroll, "5": give_score, "6": show_transcript,
        "7": show_all, "8": seed_and_demo,
    }

    while True:
        print(MENU)
        choice = input("Pilih menu: ").strip()
        if choice == "0":
            run_action(save, service, storage)
            print("Sampai jumpa!")
            break
        if choice == "9":
            run_action(save, service, storage)
        elif choice in actions:
            run_action(actions[choice], service)
        else:
            print("  Pilihan tidak dikenal.")


if __name__ == "__main__":
    main()
