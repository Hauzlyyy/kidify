"""Jalankan dengan python -m scripts.seed_demo dari akar proyek."""

from contextlib import closing

from kidify.config import data_path
from kidify.database import Database
from kidify.services import School

if __name__ == "__main__":
    with closing(Database(data_path() / "kidify.db")) as db:
        print(
            "Data demo dibuat."
            if School(db).seed()
            else "Database sudah berisi data. Tidak ada perubahan."
        )
