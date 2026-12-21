"""Jalankan secara terpisah pada desktop dengan python -m tests.gui."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import customtkinter as c

from kidify.app import TITLES, KidifyApp
from kidify.widgets import ACTIONS, Dialog
from tests.test_school import STUDENT, SUBJECT, TUTOR


def widgets(parent):
    for w in parent.winfo_children():
        yield w
        yield from widgets(w)


def click(parent, title):
    next(
        w for w in widgets(parent) if isinstance(w, c.CTkButton) and w.cget("text") == title
    ).invoke()
    parent.update_idletasks() if parent.winfo_exists() else None


class GuiTest(unittest.TestCase):
    def test_workflow(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        a = KidifyApp(folder)
        self.addCleanup(a.destroy)
        errors = []
        a.report_callback_exception = lambda *args: errors.append(args)
        a.update()

        def dialog():
            a.update()
            return next(w for w in a.winfo_children() if isinstance(w, Dialog))

        for t in TITLES:
            a.nav[t].invoke()
            a.update()
            self.assertEqual(a.page, t)
        a.show("home")
        click(a, "Tambah Siswa")
        d = dialog()
        click(d, "Simpan")
        self.assertTrue(d.error.cget("text"))
        click(d, "Batal")
        a.show("settings")
        click(a, "Buat data demo")
        click(dialog(), "Lanjutkan")
        self.assertEqual(a.school.summary()["students"], 15)
        for theme in ["Gelap", "Terang", "Sistem"]:
            a.change_theme(theme)
            for t in TITLES:
                a.nav[t].invoke()
                a.update()
                self.assertTrue(a.nav[t].winfo_ismapped())
        a.switch.invoke()
        a.geometry("1080x630")
        a.update()
        for t, data in [
            ("students", STUDENT),
            ("tutors", dict(TUTOR, code="UT")),
            ("subjects", SUBJECT),
            ("enrollments", {}),
            ("payments", {"amount": "50000"}),
        ]:
            a.show(t)
            a.update()
            click(a, ACTIONS[t])
            d = dialog()
            for f, value in data.items():
                if f == "tutor_id":
                    continue
                w = d.inputs[f]
                w.delete(0, "end")
                w.insert(0, str(value))
            click(d, "Simpan")
            self.assertFalse(d.winfo_exists(), d.error.cget("text") if d.winfo_exists() else "")
            a.update()
            a.table.tree.selection_set("0")
            if t != "payments":
                click(a, "Ubah")
                click(dialog(), "Simpan")
        self.assertEqual(a.school.rows("payments")[0]["amount"], 50000)
        a.status.current(2)
        click(a, "Terapkan")
        self.assertTrue(a.rows)
        a.table.tree.selection_set("0")
        click(a, "Bayar pilihan")
        click(dialog(), "Batal")
        click(a, "Atur ulang")
        a.update()
        a.table.tree.xview_moveto(1)
        a.table.tree.yview_moveto(1)
        self.assertGreater(a.table.tree.yview()[0], 0)
        self.assertGreater(a.table.tree.xview()[0], 0)
        a.show("enrollments")
        a.table.tree.selection_set("0")
        click(a, "Nonaktifkan")
        click(dialog(), "Lanjutkan")
        self.assertEqual(a.rows[0]["active"], "Tidak Aktif")
        a.show("students")
        a.search.insert(0, "001")
        a.refresh()
        self.assertLess(len(a.rows), 16)
        a.table.tree.selection_set("0")
        click(a, "Hapus")
        click(dialog(), "Batal")
        a.school.save("students", dict(STUDENT, code="XYZ"))
        a.search.delete(0, "end")
        a.refresh()
        a.table.tree.selection_set("0")
        click(a, "Hapus")
        click(dialog(), "Lanjutkan")
        self.assertFalse(a.school.rows("students", "XYZ"))
        a.show("reports")
        a.report.current(4)
        a.report.event_generate("<<ComboboxSelected>>")
        a.update()
        self.assertTrue(a.start.winfo_ismapped())
        for page, name, title in [
            ("reports", "out.csv", "Ekspor CSV"),
            ("settings", "copy.db", "Cadangkan"),
        ]:
            if page == "settings":
                a.show(page)
            with patch(
                "kidify.app.filedialog.asksaveasfilename", return_value=str(folder / name)
            ):
                click(a, title)
            self.assertTrue((folder / name).is_file())
        a.geometry("1200x750")
        a.show("home")
        a.update()
        for title, page in [
            ("Tambah Pendaftaran", "enrollments"),
            ("Buka pembayaran", "payments"),
            ("Lihat semua", "enrollments"),
        ]:
            a.show("home")
            click(a, title)
            if title.startswith("Tambah"):
                click(dialog(), "Batal")
            else:
                self.assertEqual(a.page, page)
        self.assertFalse(errors, errors)


if __name__ == "__main__":
    unittest.main()
