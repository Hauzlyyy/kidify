"""Ringkasan akun dan aktivitas termutakhir."""

import customtkinter as c

from .icons import BLUE, GOLD, GREEN, INK, MUTED, TINT, icon
from .models import rupiah
from .widgets import card, face, frame, label


def dashboard(app, body):
    stats = app.school.summary()
    body.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="stat")
    body.grid_rowconfigure(1, weight=1)
    for i, (key, title) in enumerate(
        [
            ("students", "Total siswa"),
            ("tutors", "Total tutor"),
            ("subjects", "Mata pelajaran"),
            ("income", "Diterima bulan ini"),
        ]
    ):
        tile = card(body)
        tile.grid(row=0, column=i, sticky="nsew", padx=(6 if i else 0, 6 if i < 3 else 0))
        header = frame(tile)
        header.pack(anchor="w", padx=17, pady=(16, 4))
        label(
            header,
            "",
            image=icon("payments" if i == 3 else key, BLUE, 18),
            width=30,
            height=30,
            fg_color=TINT,
            corner_radius=9,
        ).pack(side="left")
        label(header, title, 14, MUTED, True).pack(side="left", padx=(9, 0))
        val = rupiah(stats[key]) if i == 3 else str(stats[key])
        label(tile, val, 28 if len(val) < 12 else 19, INK, True).pack(
            anchor="w", padx=18, pady=(1, 15)
        )

    for i, table in enumerate(("enrollments", "payments")):
        panel = card(body)
        panel.grid(
            row=1,
            column=2 * i,
            columnspan=2,
            sticky="nsew",
            padx=(8 if i else 0, 0 if i else 8),
            pady=16,
        )
        top = frame(panel)
        top.pack(fill="x", padx=18, pady=(15, 5))
        label(top, ("Pembayaran" if i else "Pendaftaran") + " terbaru", 17, INK, True).pack(
            side="left"
        )
        c.CTkButton(
            top,
            text="Lihat semua",
            text_color=BLUE,
            font=face(13, True),
            fg_color="transparent",
            hover_color=TINT,
            width=86,
            command=lambda t=table: app.show(t),
        ).pack(side="right")
        rows = [r for r in app.school.rows(table) if r["id"] is not None][:4]
        if not rows:
            label(
                panel, "Belum ada " + ("pembayaran" if i else "pendaftaran") + ".", 15, MUTED
            ).pack(expand=True)
        for r in rows:
            line = frame(panel)
            line.pack(fill="both", expand=True, padx=19, pady=3)
            line.grid_columnconfigure(1, weight=1)
            line.grid_rowconfigure(0, weight=1)
            line.grid_rowconfigure(1, weight=1)
            initials = "".join(x[0].upper() for x in r["student"].split()[:2])
            label(
                line,
                initials,
                13,
                BLUE,
                True,
                width=37,
                height=37,
                corner_radius=18,
                fg_color=TINT,
                anchor="center",
            ).grid(row=0, column=0, rowspan=2, padx=(0, 12))
            for j, k in enumerate(("student", "subject")):
                text = r[k]
                if len(text) > 22:
                    text = text[:20] + "…"
                label(line, text, 14 if not j else 13, MUTED if j else INK, not j).grid(
                    row=j, column=1, sticky="nw" if j else "sw"
                )
            if i:
                label(line, rupiah(r["amount"]), 14, GREEN, True).grid(
                    row=0, column=2, sticky="se"
                )
                label(line, r["paid_on"], 13, MUTED).grid(row=1, column=2, sticky="ne")
            else:
                label(line, r["registered"], 13, MUTED).grid(
                    row=0, column=2, rowspan=2, sticky="e"
                )

    footer = card(body)
    footer.grid(row=2, column=0, columnspan=4, sticky="ew")
    label(footer, "Tagihan belum lunas", 15, INK, True).pack(
        side="left", padx=(19, 12), pady=18
    )
    label(footer, f"{stats['outstanding']} pendaftaran", 14, MUTED).pack(side="left")
    c.CTkButton(
        footer,
        text="Buka pembayaran",
        width=138,
        height=34,
        text_color=BLUE,
        font=face(14, True),
        fg_color=TINT,
        hover_color=("#DBEAFE", "#2A486B"),
        command=lambda: app.show("payments"),
    ).pack(side="right", padx=16)
    label(footer, rupiah(stats["due"]), 18, GOLD, True).pack(side="right")
