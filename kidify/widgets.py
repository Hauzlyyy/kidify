"""Komponen antarmuka bersama."""

from tkinter import font, ttk

import customtkinter as c

from .icons import BG, BLUE, CARD, INK, LINE, MUTED, RED, TINT, icon
from .models import rupiah
from .services import COLUMNS

FAMILY = "Segoe UI"
TITLES = {
    "home": "Dashboard",
    "students": "Data Siswa",
    "tutors": "Data Tutor",
    "subjects": "Mata Pelajaran",
    "enrollments": "Pendaftaran",
    "payments": "Pembayaran",
    "reports": "Laporan",
    "settings": "Pengaturan",
}
ACTIONS = {
    "students": "Tambah Siswa",
    "tutors": "Tambah Tutor",
    "subjects": "Tambah Mata Pelajaran",
    "enrollments": "Tambah Pendaftaran",
    "payments": "Catat Pembayaran",
}
AMOUNTS = {"fee", "amount", "remaining"}


def face(size=14, bold=False):
    return c.CTkFont(family=FAMILY, size=size, weight="bold" if bold else "normal")


def label(parent, text, size=14, color=INK, bold=False, **kw):
    return c.CTkLabel(
        parent,
        text=text,
        font=face(size, bold),
        text_color=color,
        height=kw.pop("height", 20),
        anchor=kw.pop("anchor", "w"),
        **kw,
    )


def frame(parent, **kw):
    return c.CTkFrame(parent, fg_color="transparent", corner_radius=0, **kw)


def card(parent):
    return c.CTkFrame(
        parent, fg_color=CARD, corner_radius=15, border_width=1, border_color=LINE
    )


def button(parent, title, command, kind="primary", plus=False, **kw):
    primary = kind == "primary"
    color = ("#FFFFFF", "#FFFFFF") if primary else RED if kind == "danger" else BLUE
    return c.CTkButton(
        parent,
        text=title,
        command=command,
        font=face(14, True),
        width=30,
        height=38,
        corner_radius=9,
        border_spacing=10,
        border_width=0 if primary else 1,
        border_color=LINE,
        fg_color="#2563EB" if primary else CARD,
        text_color=color,
        hover_color="#1D4ED8" if primary else TINT,
        image=icon("add", color, 16) if plus else None,
        **kw,
    )


def entry(parent, hint="", **kw):
    return c.CTkEntry(
        parent,
        height=40,
        font=face(),
        placeholder_text=hint,
        fg_color=CARD,
        border_width=2,
        border_color=LINE,
        text_color=INK,
        placeholder_text_color=MUTED,
        **kw,
    )


def choice(parent, values, command=None, width=180):
    # Read-only combobox uses native keyboard navigation and a themed list.
    combo = ttk.Combobox(
        parent,
        values=values,
        state="readonly",
        style="Kid.TCombobox",
        font=(FAMILY, -round(14 * parent._get_widget_scaling())),
        width=max(6, width // 9),
    )
    if values:
        combo.current(0)
    if command:
        combo.bind("<<ComboboxSelected>>", lambda _: command(combo.get()))
    return combo


def style(root):
    global FAMILY
    if FAMILY not in font.families(root):
        FAMILY = font.nametofont("TkDefaultFont").actual("family")
    s = ttk.Style(root)
    if s.theme_use() != "clam":
        s.theme_use("clam")
    mode = int(c.get_appearance_mode() == "Dark")
    bg, ink, line, muted, blue, tint, paper = [
        v[mode] for v in (CARD, INK, LINE, MUTED, BLUE, TINT, BG)
    ]
    scale = root._get_widget_scaling()
    normal = (FAMILY, -round(14 * scale))
    s.configure(
        "Treeview",
        background=bg,
        fieldbackground=bg,
        foreground=ink,
        borderwidth=0,
        rowheight=round(44 * scale),
        font=normal,
    )
    s.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    s.map("Treeview", background=[("selected", tint)], foreground=[("selected", blue)])
    s.configure(
        "Treeview.Heading",
        background=paper,
        foreground=muted,
        borderwidth=0,
        relief="flat",
        font=(FAMILY, -round(13 * scale), "bold"),
        padding=(10, 10),
    )
    s.map("Treeview.Heading", background=[("active", tint)])
    s.configure(
        "Kid.TCombobox",
        padding=(9, round(8 * scale)),
        arrowsize=14,
        foreground=ink,
        arrowcolor=blue,
        background=bg,
        bordercolor=line,
        lightcolor=bg,
        darkcolor=bg,
    )
    s.map(
        "Kid.TCombobox",
        fieldbackground=[("readonly", bg)],
        selectbackground=[("readonly", tint)],
        selectforeground=[("readonly", ink)],
        foreground=[("readonly", ink)],
        background=[("active", tint)],
    )
    for k, v in dict(
        background=bg, foreground=ink, selectBackground=tint, selectForeground=blue, font=normal
    ).items():
        root.option_add("*TCombobox*Listbox." + k, v)


class Table(c.CTkFrame):
    def __init__(self, parent, table):
        super().__init__(
            parent, fg_color=CARD, corner_radius=14, border_color=LINE, border_width=1
        )
        self.table = table
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.tree = ttk.Treeview(
            self, columns=list(COLUMNS[table]), show="headings", selectmode="browse", height=2
        )
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(12, 0), pady=(12, 0))
        for key, caption in COLUMNS[table].items():
            self.tree.heading(key, text=caption, anchor="w")
        for axis in ("x", "y"):
            horizontal = axis == "x"
            bar = c.CTkScrollbar(
                self,
                orientation="horizontal" if horizontal else "vertical",
                command=self.tree.xview if horizontal else self.tree.yview,
                button_color=("#CBD5E1", "#475569"),
            )
            bar.grid(
                row=int(horizontal),
                column=int(not horizontal),
                sticky="ew" if horizontal else "ns",
                padx=6,
                pady=6,
            )
            self.tree.configure(**{axis + "scrollcommand": bar.set})
        self.empty = label(self, "Belum ada data yang sesuai.", 15, MUTED)
        self.count = label(self, "", 13, MUTED)
        self.count.grid(row=2, column=0, sticky="w", padx=18, pady=(0, 12))

    def fill(self, rows: list[dict]):
        self.tree.delete(*self.tree.get_children())
        scale = self._get_widget_scaling()
        measure = font.Font(family=FAMILY, size=-round(14 * scale)).measure
        columns = COLUMNS[self.table]
        widths = {k: measure(v) + round(44 * scale) for k, v in columns.items()}
        for i, r in enumerate(rows):
            values = []
            for k in columns:
                value = r[k]
                text = "—" if value is None else rupiah(value) if k in AMOUNTS else str(value)
                widths[k] = max(widths[k], measure(text) + round(32 * scale))
                values.append("  " + text)
            self.tree.insert("", "end", iid=str(i), values=values)
        for k, w in widths.items():
            self.tree.column(k, width=w, minwidth=w, stretch=True)
        self.count.configure(text=f"{len(rows)} baris")
        if rows:
            self.empty.place_forget()
        else:
            self.empty.place(relx=0.5, rely=0.5, anchor="center")


class Dialog(c.CTkToplevel):
    def __init__(self, parent, title, width, height):
        super().__init__(parent, fg_color=CARD)
        self.withdraw()
        self.title(title)
        self.transient(parent)
        self.resizable(False, False)
        parent.update_idletasks()
        scale = parent._get_window_scaling()
        x = max(0, parent.winfo_rootx() + int((parent.winfo_width() - width * scale) / 2))
        y = max(0, parent.winfo_rooty() + int((parent.winfo_height() - height * scale) / 2))
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.bind("<Escape>", lambda _: self.destroy())
        self.deiconify()
        self.grab_set()
        self.after(35, self.focus_set)


def confirm(parent, text, action):
    dialog = Dialog(parent, "Konfirmasi", 460, 220)
    label(dialog, "Konfirmasi", 21, INK, True).pack(anchor="w", padx=24, pady=(20, 8))
    label(dialog, text, 15, MUTED, wraplength=400, justify="left").pack(anchor="w", padx=24)
    actions = frame(dialog)
    actions.pack(side="bottom", fill="x", padx=22, pady=22)

    def accept():
        dialog.destroy()
        action()

    button(actions, "Lanjutkan", accept).pack(side="right")
    button(actions, "Batal", dialog.destroy, "outline").pack(side="right", padx=10)
    dialog.bind("<Return>", lambda _: accept())
    return dialog
