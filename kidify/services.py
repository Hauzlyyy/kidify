"""Aturan pendaftaran, pembayaran dan pelaporan tanpa dependensi antarmuka."""

import csv
import re
from datetime import date
from pathlib import Path

from .database import FIELDS, QUERIES, Database
from .models import Student, Tutor, day, money

# Urutan kolom berlaku untuk tabel dan laporan.
COLUMNS = {
    "students": {
        "code": "NIS",
        "name": "Nama siswa",
        "level": "Jenjang",
        "phone": "Telepon",
        "joined": "Terdaftar",
        "birth": "Tanggal lahir",
        "address": "Alamat",
        "id": "ID",
    },
    "tutors": {
        "code": "Kode",
        "name": "Nama tutor",
        "specialty": "Keahlian",
        "phone": "Telepon",
        "email": "Email",
        "id": "ID",
    },
    "subjects": {
        "code": "Kode",
        "name": "Mata pelajaran",
        "level": "Jenjang",
        "tutor": "Tutor",
        "fee": "Biaya",
        "id": "ID",
    },
    "enrollments": {
        "id": "ID",
        "student": "Siswa",
        "subject": "Mata pelajaran",
        "registered": "Tanggal",
        "active": "Keaktifan",
        "fee": "Biaya",
        "tutor": "Tutor",
        "nis": "NIS",
        "subject_code": "Kode mapel",
    },
    "payments": {
        "paid_on": "Tanggal",
        "student": "Siswa",
        "subject": "Mata pelajaran",
        "amount": "Nominal",
        "remaining": "Sisa kini",
        "status": "Status kini",
        "method": "Metode",
        "fee": "Tagihan",
        "enrollment_id": "ID daftar",
        "id": "ID bayar",
        "nis": "NIS",
        "subject_code": "Kode mapel",
    },
}


def safe_cell(value: object) -> object:
    """Cegah spreadsheet menafsirkan teks pengguna sebagai rumus."""
    if isinstance(value, str) and re.match(r"^[\s\ufeff\x00-\x1f]*[=+@\-＝＋＠－]", value):
        return "'" + value
    return value


class School:
    def __init__(self, db: Database):
        self.db = db

    def save(self, table: str, raw: dict, key: int | None = None) -> int:
        with self.db.transaction():
            return self._write(table, raw, key)

    def _write(self, table: str, raw: dict, key: int | None = None) -> int:
        values = {
            field: str(raw[field]).strip() if raw.get(field) is not None else ""
            for field in FIELDS[table]
        }
        if any(not v or len(v) > 200 or "\x00" in v for v in values.values()):
            raise ValueError("Lengkapi semua kolom (maksimal 200 karakter per kolom).")
        old = self.db.get(table, key) if key is not None else None
        if table in ("students", "tutors"):
            person = Student(**values) if table == "students" else Tutor(**values)
            person.validate()
            if (
                table == "students"
                and old
                and self.db.all(
                    "SELECT 1 FROM enrollments WHERE student_id=? AND registered<?",
                    (key, values["joined"]),
                )
            ):
                raise ValueError("Siswa sudah mengikuti pelajaran sebelum tanggal ini.")
        elif table == "subjects":
            values["fee"] = money(values["fee"])
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,31}", values["code"]):
                raise ValueError("Kode mata pelajaran tidak valid.")
            self.db.get("tutors", values["tutor_id"])
        elif table == "enrollments":
            self._enroll(values, old)
        else:
            self._payment(values)
        return self.db.save(table, values, key)

    def _enroll(self, v: dict, old: dict | None) -> None:
        student = self.db.get("students", v["student_id"])
        subject = self.db.get("subjects", v["subject_id"])
        if day(v["registered"]) < student["joined"]:
            raise ValueError("Tanggal mendahului pendaftaran siswa.")
        if v["active"] not in ("0", "1"):
            raise ValueError("Status tidak valid.")
        if old and self.db.all("SELECT 1 FROM payments WHERE enrollment_id=?", (old["id"],)):
            if any(v[f] != str(old[f]) for f in ("student_id", "subject_id", "registered")):
                raise ValueError("Sudah ada pembayaran. Hanya status yang dapat diubah.")
        source = old if old and old["subject_id"] == subject["id"] else subject
        v.update(fee=source["fee"], tutor_id=source["tutor_id"])

    def _payment(self, v: dict) -> None:
        account = self.db.get("enrollments", v["enrollment_id"])
        if day(v["paid_on"]) < account["registered"]:
            raise ValueError("Pembayaran mendahului pendaftaran.")
        if v["method"] not in ("Tunai", "Transfer"):
            raise ValueError("Pilih Tunai atau Transfer.")
        v["amount"] = money(v["amount"])
        balance = self.db.all("SELECT remaining FROM balances WHERE id=?", (account["id"],))[0]
        if v["amount"] > balance["remaining"]:
            raise ValueError("Nominal melebihi sisa tagihan.")

    def rows(
        self, table: str, query: str = "", status: str = "", start: str = "", end: str = ""
    ) -> list[dict]:
        """Tanpa rentang tanggal, sertakan tagihan yang belum pernah dibayar."""
        if start:
            day(start, future=True)
        if end:
            day(end, future=True)
        if start and end and start > end:
            raise ValueError("Tanggal awal harus sebelum atau sama dengan tanggal akhir.")
        result = []
        for row in self.db.all(QUERIES[table]):
            if "active" in row:
                row["active"] = "Aktif" if row["active"] else "Tidak Aktif"
            if status and row.get("status") != status:
                continue
            when = row.get("paid_on", row.get("registered"))
            if (start or end) and (
                not when or (start and when < start) or (end and when > end)
            ):
                continue
            if any(query.strip().casefold() in str(row[c]).casefold() for c in COLUMNS[table]):
                result.append(row)
        return result

    def summary(self) -> dict:
        month = date.today().isoformat()[:7]
        return self.db.all(
            """SELECT
        (SELECT count(*) FROM students) AS students,
        (SELECT count(*) FROM tutors) AS tutors,
        (SELECT count(*) FROM subjects) AS subjects,
        (SELECT COALESCE(sum(amount),0) FROM payments WHERE paid_on LIKE ?) AS income,
        count(*) AS outstanding, COALESCE(sum(remaining),0) AS due FROM balances WHERE remaining>0""",
            (month + "%",),
        )[0]

    def export(self, path: Path, table: str, start: str = "", end: str = "") -> int:
        rows = self.rows(table, start=start, end=end)
        if table == "payments":
            rows = [r for r in rows if r["id"] is not None]
        with path.open("x", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file, delimiter=";", quoting=csv.QUOTE_ALL)
            writer.writerow(COLUMNS[table].values())
            for row in rows:
                writer.writerow(safe_cell(row[c]) for c in COLUMNS[table])
        return len(rows)

    def seed(self) -> bool:
        from .demo import populate

        with self.db.transaction():
            if any(self.db.all(f"SELECT 1 FROM {t} LIMIT 1") for t in FIELDS):
                return False
            populate(self._write)
        return True

    def deactivate(self, key: int) -> None:
        with self.db.transaction():
            data = self.db.get("enrollments", key)
            data["active"] = 0
            self._write("enrollments", data, key)
