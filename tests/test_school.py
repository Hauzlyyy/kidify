import csv
import tempfile
import unittest
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

from kidify.config import read_theme, save_theme
from kidify.database import FIELDS, Database
from kidify.models import day, money, rupiah
from kidify.services import School, safe_cell

TODAY = date.today().isoformat()
STUDENT = dict(
    code="001",
    name="Siswa Contoh",
    phone="00000000",
    level="SD",
    address="Kota Contoh",
    birth="2015-04-20",
    joined="2024-01-01",
)
TUTOR = dict(
    code="T01", name="Tutor Uji", specialty="Sains", phone="00000001", email="uji@example.com"
)
SUBJECT = dict(code="IPA", name="Sains", level="SD", tutor_id=1, fee=150000)
ENROLL = dict(student_id=1, subject_id=1, registered="2024-01-02", active=1)
PAY = dict(enrollment_id=1, amount=30000, paid_on=TODAY, method="Tunai")


class SchoolTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.db = Database(self.folder / "test.db")
        self.addCleanup(self.db.close)
        self.s = School(self.db)

    def enroll(self):
        for t, v in zip(list(FIELDS)[:4], [STUDENT, TUTOR, SUBJECT, ENROLL], strict=True):
            self.s.save(t, v)

    def test_auto_init_and_integrity(self):
        self.assertTrue(self.db.path.is_file())
        self.assertEqual(self.db.all("PRAGMA foreign_keys"), [{"foreign_keys": 1}])
        self.assertEqual(self.s.summary()["income"], 0)
        self.s.seed()
        self.assertFalse(self.db.all("PRAGMA foreign_key_check"))
        self.assertEqual(self.db.all("PRAGMA integrity_check"), [{"integrity_check": "ok"}])

    def test_seed_idempotent(self):
        self.assertTrue(self.s.seed())
        self.assertFalse(self.s.seed())
        self.assertEqual([len(self.s.rows(t)) for t in list(FIELDS)[:4]], [15, 5, 8, 20])
        self.assertEqual(
            {r["status"] for r in self.s.rows("payments")}, {"Belum Lunas", "Sebagian", "Lunas"}
        )

    def test_seed_refuses_user_data(self):
        self.s.save("students", STUDENT)
        self.assertFalse(self.s.seed())
        self.assertEqual(len(self.s.rows("students")), 1)
        self.assertFalse(self.s.rows("tutors"))

    def test_crud_and_search(self):
        for t, v in [("students", STUDENT), ("tutors", TUTOR), ("subjects", SUBJECT)]:
            key = self.s.save(t, v)
            self.s.save(t, dict(v, name="Revisi"), key)
            self.assertEqual(len(self.s.rows(t, "revISI")), 1)
            self.assertEqual(len(self.s.rows(t, v["code"])), 1)
            self.assertFalse(self.s.rows(t, "' OR 1=1"))
        for t in ("subjects", "students", "tutors"):
            self.db.delete(t, 1)
            self.assertFalse(self.s.rows(t))

    def test_duplicates(self):
        self.enroll()
        for t, v in [
            ("students", STUDENT),
            ("tutors", dict(TUTOR, code="T02")),
            ("tutors", dict(TUTOR, email="baru@example.com")),
            ("subjects", dict(SUBJECT, code="ipa")),
            ("enrollments", ENROLL),
        ]:
            with self.subTest(t=t), self.assertRaises(ValueError):
                self.s.save(t, v)

    def test_incomplete(self):
        for table in FIELDS:
            with self.assertRaises(ValueError):
                self.s.save(table, {})
        for field, value in [
            ("email", "salah"),
            ("phone", "abc"),
            ("code", "/"),
            ("name", "  "),
        ]:
            with self.assertRaises(ValueError):
                self.s.save("tutors", dict(TUTOR, **{field: value}))

    def test_dates(self):
        for value in [
            "2026-02-29",
            "20241201",
            "31-12-2024",
            (date.today() + timedelta(days=1)).isoformat(),
        ]:
            with self.assertRaises(ValueError):
                day(value)
        self.enroll()
        for t, v, k in [
            ("students", dict(STUDENT, joined=TODAY), 1),
            ("enrollments", dict(ENROLL, registered="2023-01-01"), 1),
            ("payments", dict(PAY, paid_on="2024-01-01"), None),
        ]:
            with self.assertRaises(ValueError):
                self.s.save(t, v, k)

    def test_rollback(self):
        with self.assertRaises(ValueError), self.db.transaction():
            self.db.save("students", STUDENT)
            self.db.save("students", STUDENT)
        self.assertFalse(self.s.rows("students"))

    def test_relations(self):
        self.enroll()
        for t in FIELDS:
            with self.assertRaises(ValueError):
                self.db.delete(t, 1)
        with self.assertRaises(ValueError):
            self.s.save("subjects", dict(SUBJECT, tutor_id=99, code="X"))

    def test_snapshot_and_reactivation(self):
        self.enroll()
        self.s.save("tutors", dict(TUTOR, code="T2", email="lain@example.com"))
        self.s.save("subjects", dict(SUBJECT, fee=400000, tutor_id=2), 1)
        self.s.deactivate(1)
        self.s.save("enrollments", ENROLL)
        with self.assertRaises(ValueError):
            self.s.save("enrollments", ENROLL, 1)
        self.assertEqual(
            [(r["fee"], r["tutor_id"]) for r in self.s.rows("enrollments")],
            [(400000, 2), (150000, 1)],
        )

    def test_payment_lock(self):
        self.enroll()
        self.s.save("payments", PAY)
        with self.assertRaises(ValueError):
            self.s.save("enrollments", dict(ENROLL, registered=TODAY), 1)
        with self.assertRaises(ValueError):
            self.s.save("payments", PAY, 1)
        self.s.deactivate(1)
        self.assertEqual(self.s.summary()["due"], 120000)

    def test_invalid_payments(self):
        self.enroll()
        for amount in [-1, 0, 1.5, "1.2", "1e4", "1234567890123", 150001]:
            with self.assertRaises(ValueError):
                self.s.save("payments", dict(PAY, amount=amount))
        with self.assertRaises(ValueError):
            self.s.save("payments", dict(PAY, method="lain"))
        self.assertEqual(self.s.summary()["due"], 150000)

    def test_installments_and_summary(self):
        self.enroll()
        self.assertEqual(self.s.rows("payments")[0]["status"], "Belum Lunas")
        self.s.save("payments", PAY)
        self.assertEqual(self.s.rows("payments")[0]["status"], "Sebagian")
        self.assertEqual(
            self.s.summary(),
            dict(students=1, tutors=1, subjects=1, due=120000, income=30000, outstanding=1),
        )
        with self.assertRaises(ValueError), self.db.transaction():
            self.db.save("payments", dict(PAY, amount=120001))
        self.s.save("payments", dict(PAY, amount="120.000", method="Transfer"))
        self.assertEqual(self.s.summary()["due"], 0)
        self.assertEqual(len(self.s.rows("payments", status="Lunas")), 2)
        self.assertEqual(rupiah(money("1.250.000")), "Rp1.250.000")

    def test_filters(self):
        self.enroll()
        self.s.save("payments", dict(PAY, paid_on="2024-01-03"))
        self.s.save("payments", PAY)
        self.assertEqual(self.s.summary()["income"], 30000)
        self.assertEqual(len(self.s.rows("payments", "001", "Sebagian", TODAY, TODAY)), 1)
        with self.assertRaises(ValueError):
            self.s.rows("payments", start=TODAY, end="2024-01-03")
        self.assertEqual(self.s.export(self.folder / "test.csv", "payments", TODAY, TODAY), 1)

    def test_csv(self):
        self.enroll()
        self.s.save("students", dict(STUDENT, name="=1+1", address='É; "Contoh"'), 1)
        for t in FIELDS:
            file = self.folder / (t + ".csv")
            self.assertEqual(self.s.export(file, t), 0 if t == "payments" else 1)
            self.assertTrue(file.read_bytes().startswith(b"\xef\xbb\xbf"))
        with (self.folder / "students.csv").open(encoding="utf-8-sig") as f:
            row = next(csv.DictReader(f, delimiter=";"))
            self.assertEqual(row["Nama siswa"], "'=1+1")
            self.assertEqual(row["Alamat"], 'É; "Contoh"')
        for value in ["+1", " -2", "\t@x", "\ufeff=1", "＝2"]:
            self.assertTrue(safe_cell(value).startswith("'"))

    def test_backup_and_reopen(self):
        self.enroll()
        dest = self.folder / "copy.db"
        self.db.backup(dest)
        with self.assertRaises(FileExistsError):
            self.db.backup(dest)
        for path in [dest, self.db.path]:
            with closing(Database(path)) as db:
                self.assertEqual(School(db).summary(), self.s.summary())

    def test_theme(self):
        self.assertEqual(read_theme(self.folder), "Sistem")
        for name in ["Gelap", "Terang", "Sistem"]:
            save_theme(self.folder, name)
            self.assertEqual(read_theme(self.folder), name)
