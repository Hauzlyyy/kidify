"""Form tambah dan ubah dengan sumber pilihan dari database."""

import sqlite3
from datetime import date

from .database import FIELDS
from .icons import BLUE, INK, MUTED, RED, TINT
from .models import rupiah
from .widgets import ACTIONS, Dialog, button, choice, entry, frame, label

LABELS = {
    "name": "Nama lengkap",
    "birth": "Tanggal lahir",
    "joined": "Tanggal pendaftaran",
    "level": "Jenjang",
    "phone": "Nomor telepon",
    "address": "Alamat",
    "specialty": "Bidang keahlian",
    "email": "Email",
    "tutor_id": "Tutor pengajar",
    "fee": "Biaya belajar (Rp)",
    "student_id": "Siswa",
    "subject_id": "Mata pelajaran",
    "registered": "Tanggal pendaftaran",
    "active": "Status",
    "enrollment_id": "Tagihan pendaftaran",
    "amount": "Nominal pembayaran (Rp)",
    "paid_on": "Tanggal pembayaran",
    "method": "Metode",
}
DATES = ("birth", "joined", "registered", "paid_on")
REFERENCES = {
    "student_id": "students",
    "tutor_id": "tutors",
    "subject_id": "subjects",
    "enrollment_id": "enrollments",
}


class Editor(Dialog):
    def __init__(self, app, table, key=None, selected=None):
        self.school = app.school
        self.table = table
        self.key = key
        self.old = self.school.db.get(table, key) if key else {}
        self.inputs = {}
        self.options = {}
        fields = FIELDS[table]
        for field in fields:
            if field in REFERENCES:
                rows = self.school.rows(REFERENCES[field])
                if field == "enrollment_id":
                    opts = {
                        f"#{r['id']}   {r['student']}  ·  {r['subject']}": r
                        for r in rows
                        if r["remaining"]
                    }
                else:
                    opts = {f"{r['code']}   {r['name']}": r for r in rows}
                if not opts:
                    raise ValueError(
                        {
                            "student_id": "Tambahkan siswa terlebih dahulu.",
                            "tutor_id": "Tambahkan tutor terlebih dahulu.",
                            "subject_id": "Tambahkan mata pelajaran terlebih dahulu.",
                            "enrollment_id": "Tidak ada tagihan yang tersisa.",
                        }[field]
                    )
                self.options[field] = opts
        info = table in ("enrollments", "payments")
        title = ACTIONS[table].replace("Tambah", "Ubah") if key else ACTIONS[table]
        super().__init__(app, title, 654, 518 if table == "students" else 510 if info else 452)
        label(self, title, 23, INK, True).pack(anchor="w", padx=28, pady=(24, 6))
        label(
            self,
            "Semua kolom wajib diisi.  •  Format tanggal TTTT-BB-HH"
            if any(f in DATES for f in fields)
            else "Semua kolom wajib diisi.",
            14,
            MUTED,
        ).pack(anchor="w", padx=28)
        box = frame(self)
        box.pack(fill="x", padx=22, pady=(12, 0))
        box.grid_columnconfigure((0, 1), weight=1, uniform="field")
        index = 0
        for f in fields:
            span = 2 if f == "enrollment_id" or f == fields[-1] and index % 2 == 0 else 1
            title = LABELS.get(
                f,
                "NIS"
                if table == "students"
                else "Kode tutor"
                if table == "tutors"
                else "Kode mata pelajaran",
            )
            if table == "subjects" and f == "name":
                title = "Nama mata pelajaran"
            row, col = divmod(index, 2)
            label(box, title, 13, INK, True).grid(
                row=row * 2, column=col, columnspan=span, sticky="w", padx=6, pady=(10, 5)
            )
            value = self.old.get(
                f, date.today().isoformat() if f in DATES and f != "birth" else ""
            )
            if f in REFERENCES:
                opts = self.options[f]
                w = choice(box, list(opts), self.preview)
                target = selected if f == "enrollment_id" else value
                for caption, record in opts.items():
                    if record["id"] == target:
                        w.set(caption)
            elif f in ("method", "active"):
                w = choice(
                    box, ["Tunai", "Transfer"] if f == "method" else ["Aktif", "Tidak Aktif"]
                )
                if f == "active" and value == 0:
                    w.current(1)
            else:
                w = entry(
                    box,
                    "TTTT-BB-HH"
                    if f in DATES
                    else "Contoh 150000"
                    if f in ("fee", "amount")
                    else "",
                )
                if value != "":
                    w.insert(0, str(value))
            self.inputs[f] = w
            w.grid(row=row * 2 + 1, column=col, columnspan=span, sticky="ew", padx=6)
            index += span
        if info:
            self.note = label(
                self,
                "",
                14,
                BLUE,
                True,
                wraplength=560,
                justify="left",
                fg_color=TINT,
                corner_radius=8,
                height=44,
                padx=12,
            )
            self.note.pack(fill="x", padx=28, pady=(14, 0))
            self.preview()
        actions = frame(self)
        actions.pack(side="bottom", fill="x", padx=28, pady=(0, 22))
        button(actions, "Simpan", self.submit).pack(side="right")
        button(actions, "Batal", self.destroy, "outline").pack(side="right", padx=10)
        self.error = label(self, "", 13, RED, wraplength=595, justify="left")
        self.error.pack(anchor="w", padx=28, pady=(8, 0))
        self.bind("<Return>", lambda _: self.submit())
        self.after(70, next(iter(self.inputs.values())).focus_set)

    def preview(self, *_):
        if self.table == "payments":
            r = self.options["enrollment_id"][self.inputs["enrollment_id"].get()]
            self.note.configure(
                text=f"Tagihan {rupiah(r['fee'])}    ·    Sisa {rupiah(r['remaining'])}    ·    {r['registered']}"
            )
        elif self.table == "enrollments":
            r = self.options["subject_id"][self.inputs["subject_id"].get()]
            if r["id"] == self.old.get("subject_id"):
                tutor = self.school.db.get("tutors", self.old["tutor_id"])["name"]
                cost = self.old["fee"]
            else:
                tutor, cost = r["tutor"], r["fee"]
            self.note.configure(text=f"Tutor {tutor}    ·    Biaya {rupiah(cost)}")

    def submit(self):
        values = {k: w.get() for k, w in self.inputs.items()}
        for f, opts in self.options.items():
            values[f] = opts[values[f]]["id"]
        if "active" in values:
            values["active"] = int(values["active"] == "Aktif")
        try:
            self.school.save(self.table, values, self.key)
        except ValueError as exc:
            self.error.configure(text=str(exc))
            return
        except sqlite3.Error:
            self.error.configure(text="Gagal menyimpan. Periksa akses database dan coba lagi.")
            return
        self.destroy()
        self.master.show(self.table)
        self.master.notify("Data berhasil disimpan.")
