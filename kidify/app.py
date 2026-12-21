"""Jendela utama dan navigasi Kidify."""

import sqlite3
from datetime import date
from pathlib import Path
from tkinter import filedialog

import customtkinter as c

from . import VERSION
from .config import ASSETS, THEMES, data_path, read_theme, save_theme
from .dashboard import dashboard
from .database import Database
from .forms import Editor
from .icons import BG, BLUE, INK, MUTED, SIDE, TINT, icon
from .services import School
from .widgets import (
    ACTIONS,
    TITLES,
    Table,
    button,
    card,
    choice,
    confirm,
    entry,
    face,
    frame,
    label,
    style,
)

DESCRIPTIONS = {
    "home": "Ringkasan kegiatan bimbingan belajar Anda.",
    "students": "Kelola identitas dan kontak siswa.",
    "tutors": "Kelola profil dan bidang keahlian tutor.",
    "subjects": "Atur pengajar, jenjang, dan biaya belajar.",
    "enrollments": "Lihat riwayat dan ubah keaktifan peserta.",
    "payments": "Sisa dan status menunjukkan kondisi tagihan saat ini.",
    "reports": "Simpan salinan data dalam format CSV untuk Excel.",
    "settings": "Sesuaikan tampilan dan kelola data lokal.",
}


class KidifyApp(c.CTk):
    def __init__(self, folder: Path | None = None):
        self.folder = folder or data_path()
        self.theme = read_theme(self.folder)
        c.set_appearance_mode(THEMES[self.theme])
        super().__init__(fg_color=BG)
        self.school = School(Database(self.folder / "kidify.db"))
        self.title("Kidify  •  Bimbingan Belajar")
        self.after(
            250,
            lambda: (
                self.iconbitmap(str(ASSETS / "kidify.ico"))
                if self.tk.call("tk", "windowingsystem") == "win32"
                else None
            ),
        )
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        # Sisakan ruang untuk bilah judul dan taskbar, termasuk pada layar HiDPI.
        dpi = c.ScalingTracker.get_window_dpi_scaling(self)
        scale = min(dpi, (sw - 40) / 1110, (sh - 136) / 640)
        c.set_widget_scaling(scale / dpi)
        c.set_window_scaling(scale / dpi)
        width, height = min(1200, int((sw - 40) / scale)), min(750, int((sh - 136) / scale))
        self.geometry(f"{width}x{height}+{int((sw - width * scale) / 2)}+10")
        self.minsize(1080, 630)
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        side = c.CTkFrame(self, fg_color=SIDE, corner_radius=0, width=210)
        side.grid(row=0, column=0, sticky="ns")
        side.grid_propagate(False)
        side.grid_columnconfigure(0, weight=1)
        side.grid_rowconfigure(9, weight=1)
        label(
            side, "  Kidify", 26, BLUE, True, image=icon("logo", size=42), compound="left"
        ).grid(row=0, column=0, sticky="w", padx=22, pady=(25, 28))
        self.nav = {}
        for i, (key, title) in enumerate(TITLES.items(), 1):
            nav = c.CTkButton(
                side,
                text="  " + title,
                anchor="w",
                corner_radius=9,
                font=face(15, True),
                height=44,
                border_spacing=12,
                hover_color=TINT,
                command=lambda t=key: self.show(t),
            )
            nav.grid(row=i, column=0, sticky="ew", padx=13, pady=3)
            self.nav[key] = nav
        self.switch = button(side, "Tema", self.toggle, "outline")
        self.switch.grid(row=10, column=0, sticky="ew", padx=18)
        label(side, f"Kidify    v{VERSION}", 13, MUTED).grid(row=11, column=0, pady=15)
        self.content = frame(self)
        self.content.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(1, weight=1)
        self.page = "home"
        self.toast = None
        self.mode = ""
        self.check_theme()
        self.show("home")

    def destroy(self):
        if hasattr(self, "school"):
            self.school.db.close()
        super().destroy()

    def update_style(self):
        if self.mode != c.get_appearance_mode():
            self.mode = c.get_appearance_mode()
            style(self)
            dark = self.mode == "Dark"
            self.switch.configure(
                text="Mode terang" if dark else "Mode gelap",
                image=icon("sun" if dark else "moon", BLUE, 17),
            )

    def check_theme(self):
        self.update_style()
        self.after(500, self.check_theme)

    def toggle(self):
        self.change_theme("Terang" if c.get_appearance_mode() == "Dark" else "Gelap")

    def change_theme(self, value):
        try:
            save_theme(self.folder, value)
        except OSError:
            self.notify("Tidak dapat menyimpan preferensi.", True)
            return
        self.theme = value
        c.set_appearance_mode(THEMES[value])
        self.update_style()
        if self.page == "settings":
            self.show("settings")

    def notify(self, text, error=False):
        if self.toast and self.toast.winfo_exists():
            self.toast.destroy()
        toast = self.toast = label(
            self,
            text,
            14,
            ("#FFFFFF", "#FFFFFF"),
            True,
            fg_color="#B91C1C" if error else "#15803D",
            height=42,
            padx=18,
            corner_radius=10,
        )
        toast.place(relx=0.58, rely=0.92, anchor="center")
        toast.after(4200, toast.destroy)

    def attempt(self, action):
        try:
            return action()
        except ValueError as exc:
            self.notify(str(exc), True)
        except FileExistsError:
            self.notify("Berkas sudah ada. Pilih nama baru.", True)
        except (OSError, sqlite3.Error):
            self.notify("Operasi gagal. Periksa akses berkas atau database.", True)

    def show(self, page):
        if self.toast and self.toast.winfo_exists():
            self.toast.destroy()
        self.page = page
        for child in self.content.winfo_children():
            child.destroy()
        for k, nav in self.nav.items():
            active = k == page
            nav.configure(
                image=icon(k, BLUE if active else MUTED),
                text_color=BLUE if active else MUTED,
                fg_color=TINT if active else "transparent",
            )
        header = frame(self.content)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 21))
        left = frame(header)
        left.pack(side="left")
        label(left, TITLES[page], 28, INK, True).pack(anchor="w")
        label(left, DESCRIPTIONS[page], 14, MUTED).pack(anchor="w", pady=(4, 0))
        if page == "home":
            button(
                header, ACTIONS["enrollments"], lambda: self.edit("enrollments"), plus=True
            ).pack(side="right")
            button(
                header, ACTIONS["students"], lambda: self.edit("students"), "outline", True
            ).pack(side="right", padx=10)
        elif page in ACTIONS:
            button(header, ACTIONS[page], lambda: self.edit(page), plus=True).pack(side="right")
        body = frame(self.content)
        body.grid(row=1, column=0, sticky="nsew")
        if page == "home":
            dashboard(self, body)
        elif page == "settings":
            self.settings(body)
        elif page == "reports":
            self.reports(body)
        else:
            self.records(body)

    def edit(self, table, key=None, selected=None):
        return self.attempt(lambda: Editor(self, table, key, selected))

    def records(self, body):
        bar = frame(body)
        bar.pack(fill="x", pady=(0, 14))
        self.search = entry(bar, "Cari nama, kode, atau data lain…", width=275)
        self.search.pack(side="left", fill="x", expand=True)
        self.search.bind("<KeyRelease>", lambda _: self.refresh())
        if self.page == "payments":
            self.status = choice(
                bar,
                ["Semua status", "Belum Lunas", "Sebagian", "Lunas"],
                lambda _: self.refresh(),
                132,
            )
            self.status.pack(side="left", padx=10)
            button(bar, "Bayar pilihan", self.modify, "outline").pack(side="right")
            period = frame(body)
            period.pack(fill="x", pady=(0, 14))
            self.period(period)
            button(period, "Terapkan", self.refresh, "outline").pack(side="left")
            button(period, "Atur ulang", lambda: self.show("payments"), "outline").pack(
                side="left", padx=8
            )
        else:
            button(bar, "Ubah", self.modify, "outline").pack(side="left", padx=10)
            enroll = self.page == "enrollments"
            button(bar, "Nonaktifkan" if enroll else "Hapus", self.remove, "danger").pack(
                side="right"
            )
        self.table = Table(body, self.page)
        self.table.pack(fill="both", expand=True)
        for event in ("<Double-1>", "<Return>"):
            self.table.tree.bind(event, lambda _: self.modify())
        self.refresh()

    def period(self, parent):
        label(parent, "Periode", 14, MUTED).pack(side="left")
        self.start = entry(parent, "TTTT-BB-HH", width=132)
        self.start.pack(side="left", padx=10)
        label(parent, "sampai", 14, MUTED).pack(side="left")
        self.end = entry(parent, "TTTT-BB-HH", width=132)
        self.end.pack(side="left", padx=10)

    def refresh(self):
        filters = []
        if self.page == "payments":
            filters = [
                self.status.get() if self.status.current() > 0 else "",
                self.start.get().strip(),
                self.end.get().strip(),
            ]
        try:
            self.rows = self.school.rows(self.page, self.search.get(), *filters)
        except ValueError as exc:
            self.notify(str(exc), True)
            self.rows = []
        self.table.fill(self.rows)

    def selected(self):
        selection = self.table.tree.selection()
        if not selection:
            self.notify("Pilih satu baris terlebih dahulu.", True)
            return None
        return self.rows[int(selection[0])]

    def modify(self):
        row = self.selected()
        if row:
            if self.page == "payments":
                if not row["remaining"]:
                    return self.notify("Tagihan ini sudah lunas.", True)
                return self.edit(self.page, selected=row["enrollment_id"])
            return self.edit(self.page, row["id"])

    def remove(self):
        row = self.selected()
        if not row:
            return
        table = self.page
        enroll = table == "enrollments"
        if enroll and row["active"] == "Tidak Aktif":
            return self.notify("Pendaftaran ini sudah tidak aktif.", True)

        def commit():
            if enroll:
                self.school.deactivate(row["id"])
            else:
                self.school.db.delete(table, row["id"])
            self.refresh()
            self.notify("Pendaftaran dinonaktifkan." if enroll else "Data dihapus.")

        text = (
            f"Nonaktifkan pendaftaran #{row['id']}? Riwayat dan sisa tagihan tetap tersimpan."
            if enroll
            else f"Hapus {row['name'][:48]} ({row['code']})? Tindakan ini tidak dapat dibatalkan."
        )
        return confirm(self, text, lambda: self.attempt(commit))

    def settings(self, body):
        def section(title, text, action):
            panel = card(body)
            panel.pack(fill="x", pady=(0, 13))
            action(panel).pack(side="right", padx=20)
            label(panel, title, 17, INK, True).pack(anchor="w", padx=20, pady=(17, 4))
            label(panel, text, 14, MUTED, wraplength=535, justify="left").pack(
                anchor="w", padx=20, pady=(0, 17)
            )

        def theme(panel):
            combo = choice(panel, list(THEMES), self.change_theme)
            combo.set(self.theme)
            return combo

        section("Tema", "Mode sistem mengikuti preferensi tampilan perangkat.", theme)
        section(
            "Database lokal",
            str(self.school.db.path),
            lambda p: button(p, "Cadangkan", lambda: self.attempt(self.backup), "outline"),
        )
        section(
            "Data demo",
            "Isi database kosong dengan data fiktif untuk mencoba Kidify.",
            lambda p: button(p, "Buat data demo", self.demo),
        )
        section(
            "Tentang Kidify",
            "Aplikasi desktop untuk mengelola bimbingan belajar secara luring.",
            lambda p: label(p, "Versi " + VERSION, 14, BLUE, True),
        )

    def demo(self):
        def create():
            if not self.school.seed():
                raise ValueError("Data demo hanya bisa dibuat pada database kosong.")
            self.show("home")
            self.notify("Data demo berhasil dibuat.")

        return confirm(
            self,
            "Buat data contoh di database ini? Data demo akan disimpan seperti data biasa.",
            lambda: self.attempt(create),
        )

    def destination(self, extension, name):
        return filedialog.asksaveasfilename(
            parent=self,
            title="Simpan sebagai berkas baru",
            defaultextension=extension,
            initialfile=f"kidify-{name}-{date.today()}{extension}",
            filetypes=[
                ("Database SQLite" if extension == ".db" else "CSV UTF-8", "*" + extension)
            ],
        )

    def backup(self):
        path = self.destination(".db", "cadangan")
        if path:
            self.school.db.backup(Path(path))
            self.notify("Cadangan database berhasil dibuat.")

    def reports(self, body):
        panel = card(body)
        panel.pack(fill="x")
        label(panel, "Ekspor data", 19, INK, True).pack(anchor="w", padx=24, pady=(21, 5))
        label(
            panel,
            "Pilih jenis laporan. Kosongkan kedua tanggal untuk seluruh periode.",
            14,
            MUTED,
        ).pack(anchor="w", padx=24)
        period = frame(panel)

        def change(value):
            if value in ("Pembayaran", "Pendaftaran"):
                period.pack(anchor="w", padx=24, pady=(0, 14), before=info)
            else:
                period.pack_forget()

        self.report = choice(panel, [TITLES[k] for k in ACTIONS], change, 250)
        self.report.pack(anchor="w", padx=24, pady=18)
        self.period(period)
        info = label(
            panel,
            "Laporan pembayaran hanya memuat transaksi. Status dan sisa dihitung per hari ini.",
            14,
            MUTED,
        )
        info.pack(anchor="w", padx=24)
        button(panel, "Ekspor CSV", lambda: self.attempt(self.export)).pack(
            anchor="w", padx=24, pady=24
        )

    def export(self):
        kind = list(ACTIONS)[self.report.current()]
        dates = (
            (self.start.get().strip(), self.end.get().strip())
            if kind in ("enrollments", "payments")
            else ()
        )
        path = self.destination(".csv", kind)
        if path:
            count = self.school.export(Path(path), kind, *dates)
            self.notify(f"{count} baris berhasil diekspor.")
