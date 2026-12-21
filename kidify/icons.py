"""Ikon garis Kidify digambar langsung dari koordinat lokal pada kisi 24 unit."""

from functools import lru_cache

import customtkinter as c
from PIL import Image, ImageDraw

BLUE = ("#2563EB", "#60A5FA")
INK = ("#0F172A", "#F8FAFC")
MUTED = ("#53667F", "#A6B8CE")
LINE = ("#E2E8F0", "#334155")
CARD = ("#FFFFFF", "#1E293B")
SIDE = ("#FFFFFF", "#111827")
BG = ("#F8FAFC", "#0F172A")
TINT = ("#EAF2FF", "#1C365A")
GREEN = ("#15803D", "#4ADE80")
GOLD = ("#B45309", "#FDBA74")
RED = ("#DC2626", "#FCA5A5")


def mark() -> Image.Image:
    im = Image.new("RGBA", (256, 256))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 255, 255), 60, "#2563EB")
    d.polygon([(36, 70), (110, 94), (110, 207), (36, 183)], "#BAE6FD")
    d.polygon([(221, 70), (147, 94), (147, 207), (221, 183)], "#38BDF8")
    d.line([(104, 48), (104, 184)], "white", 21)
    d.line([(183, 46), (105, 114), (188, 181)], "white", 22, joint="curve")
    return im


def draw(name: str, color: str) -> Image.Image:
    im = Image.new("RGBA", (144, 144))
    d = ImageDraw.Draw(im)

    def line(*points):
        d.line([v * 6 for v in points], color, 11, joint="curve")

    def box(x, y, a, b, r=2):
        d.rounded_rectangle((x * 6, y * 6, a * 6, b * 6), r * 6, outline=color, width=11)

    def circle(x, y, r):
        box(x - r, y - r, x + r, y + r, r)

    match name:
        case "home":
            for x in (2, 13):
                for y in (2, 13):
                    box(x, y, x + 9, y + 9)
        case "students":
            line(1, 9, 12, 4, 23, 9, 12, 14, 1, 9)
            line(5, 11, 5, 17, 12, 20, 19, 17, 19, 11)
            line(22, 9, 22, 16)
        case "tutors":
            circle(9, 8, 5)
            line(2, 21, 2, 19, 4, 16, 14, 16, 16, 19, 16, 21)
            line(16, 4, 19, 6, 19, 10, 16, 12)
            line(18, 16, 21, 18, 21, 21)
        case "subjects":
            line(
                12,
                6,
                7,
                4,
                2,
                4,
                2,
                19,
                7,
                19,
                12,
                21,
                17,
                19,
                22,
                19,
                22,
                4,
                17,
                4,
                12,
                6,
                12,
                21,
            )
        case "enrollments":
            box(4, 4, 20, 22)
            box(8, 2, 16, 7)
            line(8, 14, 11, 17, 16, 11)
        case "payments":
            box(2, 4, 22, 20, 3)
            line(3, 10, 21, 10)
            line(6, 15, 12, 15)
        case "reports":
            line(3, 3, 3, 21, 22, 21)
            for x, y in [(8, 12), (13, 5), (18, 9)]:
                line(x, 18, x, y)
        case "settings":
            for y, x in [(5, 8), (12, 16), (19, 10)]:
                line(2, y, x - 2, y)
                line(x + 2, y, 22, y)
                circle(x, y, 3)
        case "add":
            line(3, 12, 21, 12)
            line(12, 3, 12, 21)
        case "moon":
            line(
                12,
                2,
                7,
                4,
                3,
                9,
                3,
                15,
                8,
                21,
                15,
                21,
                20,
                17,
                21,
                13,
                16,
                15,
                11,
                13,
                9,
                8,
                12,
                2,
            )
        case "sun":
            circle(12, 12, 6)
            for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (-1, -1), (1, -1)):
                k = 0.72 if x * y else 1
                line(12 + x * 8 * k, 12 + y * 8 * k, 12 + x * 11 * k, 12 + y * 11 * k)
    return im


@lru_cache(maxsize=40)
def icon(name: str, colors: tuple = MUTED, size: int = 19) -> c.CTkImage:
    if name == "logo":
        return c.CTkImage(mark(), size=(size, size))
    return c.CTkImage(*(draw(name, color) for color in colors), size=(size, size))
