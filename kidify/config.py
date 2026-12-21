import os
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
THEMES = {"Terang": "Light", "Gelap": "Dark", "Sistem": "System"}


def data_path() -> Path:
    return Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share") / "Kidify"


def read_theme(folder: Path) -> str:
    try:
        value = (folder / "tema.txt").read_text(encoding="utf8").strip()
    except OSError:
        return "Sistem"
    return value if value in THEMES else "Sistem"


def save_theme(folder: Path, value: str) -> None:
    if value not in THEMES:
        raise ValueError("Tema tidak dikenal.")
    (folder / "tema.txt").write_text(value, encoding="utf8")
