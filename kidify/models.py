"""Validasi masukan sebelum membuka transaksi penulisan."""

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date


def day(value: str, *, future: bool = False) -> str:
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError
    except ValueError:
        raise ValueError("Gunakan tanggal yang valid dengan format TTTT-BB-HH.") from None
    if not future and parsed > date.today():
        raise ValueError("Tanggal tidak boleh di masa depan.")
    return value


def rupiah(amount: int) -> str:
    return f"Rp{amount:,}".replace(",", ".")


def money(text: str) -> int:
    if not re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+)", text):
        raise ValueError("Isi nominal dengan angka rupiah bulat, misalnya 150000.")
    digits = text.replace(".", "")
    if len(digits) > 12 or int(digits) < 1:
        raise ValueError("Nominal harus positif dengan maksimal 12 digit.")
    return int(digits)


@dataclass(frozen=True)
class Person(ABC):
    code: str
    name: str
    phone: str

    @abstractmethod
    def validate(self) -> None:
        if not self.name.strip() or not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9._-]{0,31}", self.code
        ):
            raise ValueError("Isi nama dan NIS atau kode yang valid (maksimal 32 karakter).")
        if not re.fullmatch(r"\+?[0-9]{6,16}", self.phone):
            raise ValueError("Nomor telepon harus terdiri dari 6–16 digit, boleh diawali +.")


@dataclass(frozen=True)
class Student(Person):
    birth: str
    level: str
    address: str
    joined: str

    def validate(self) -> None:
        super().validate()
        if day(self.birth) >= day(self.joined):
            raise ValueError("Tanggal lahir harus sebelum tanggal pendaftaran.")


@dataclass(frozen=True)
class Tutor(Person):
    specialty: str
    email: str

    def validate(self) -> None:
        super().validate()
        if not re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", self.email):
            raise ValueError("Alamat email tutor tidak valid.")
