"""Penyimpanan SQLite. Nama tabel dan kolom hanya berasal dari skema internal."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

FIELDS = {
    "students": ("code", "name", "birth", "level", "phone", "address", "joined"),
    "tutors": ("code", "name", "specialty", "phone", "email"),
    "subjects": ("code", "name", "level", "tutor_id", "fee"),
    "enrollments": ("student_id", "subject_id", "registered", "active"),
    "payments": ("enrollment_id", "amount", "paid_on", "method"),
}
QUERIES = {
    "students": "SELECT * FROM students ORDER BY id DESC",
    "tutors": "SELECT * FROM tutors ORDER BY id DESC",
    "subjects": "SELECT m.*, t.name AS tutor FROM subjects m JOIN tutors t ON t.id=m.tutor_id ORDER BY m.id DESC",
    "enrollments": "SELECT * FROM balances ORDER BY registered DESC,id DESC",
    "payments": """SELECT p.id,b.id AS enrollment_id,b.student,b.nis,b.subject,b.subject_code,
 b.fee,p.paid_on,p.amount,p.method,b.remaining,b.status FROM balances b
 LEFT JOIN payments p ON b.id=p.enrollment_id ORDER BY p.paid_on DESC,p.id DESC,b.id DESC""",
}


class Database:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(path, isolation_level=None)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA foreign_keys = ON")
        self._db.executescript(
            Path(__file__).with_name("schema.sql").read_text(encoding="utf8")
        )

    @contextmanager
    def transaction(self) -> Iterator[None]:
        """Kunci penulis sebelum membaca saldo atau memeriksa data demo."""
        try:
            with self._db:
                self._db.execute("BEGIN IMMEDIATE")
                yield
        except sqlite3.IntegrityError as exc:
            message = str(exc)
            if "UNIQUE" in message:
                if "enrollments" in message:
                    raise ValueError("Siswa sudah aktif di mata pelajaran ini.") from exc
                raise ValueError("NIS, kode, atau email sudah digunakan.") from exc
            if "overpayment" in message:
                raise ValueError("Nominal melebihi sisa tagihan.") from exc
            raise ValueError("Data masih digunakan atau referensi tidak valid.") from exc

    def all(self, sql: str, args: tuple = ()) -> list[dict]:
        return [dict(row) for row in self._db.execute(sql, args)]

    def get(self, table: str, key: int) -> dict:
        if table not in FIELDS:
            raise ValueError("Jenis data tidak valid.")
        row = self._db.execute(f"SELECT * FROM {table} WHERE id=?", (key,)).fetchone()
        if row is None:
            raise ValueError("Data tidak ditemukan. Muat ulang halaman.")
        return dict(row)

    def save(self, table: str, values: dict, key: int | None = None) -> int:
        columns = FIELDS[table]
        if table == "enrollments":
            columns += ("fee", "tutor_id")
        args = tuple(values[col] for col in columns)
        if key is None:
            marks = ",".join("?" for _ in columns)
            return self._db.execute(
                f"INSERT INTO {table} ({','.join(columns)}) VALUES ({marks})", args
            ).lastrowid
        if table == "payments":
            raise ValueError("Pembayaran tidak dapat diubah.")
        assignments = ",".join(f"{c}=?" for c in columns)
        self._db.execute(f"UPDATE {table} SET {assignments} WHERE id=?", (*args, key))
        return key

    def delete(self, table: str, key: int) -> None:
        if table not in ("students", "tutors", "subjects"):
            raise ValueError("Riwayat transaksi dilindungi.")
        with self.transaction():
            self.get(table, key)
            self._db.execute(f"DELETE FROM {table} WHERE id=?", (key,))

    def backup(self, target: Path) -> None:
        """Tolak lokasi yang sudah terisi, termasuk database aktif."""
        with target.open("xb"):
            pass
        with closing(sqlite3.connect(target)) as dest:
            dest.execute("PRAGMA foreign_keys=ON")
            self._db.backup(dest)

    def close(self) -> None:
        self._db.close()
