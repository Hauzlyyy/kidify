"""Contoh sintetis. Nomor berawalan nol berulang sengaja tidak operasional."""

from collections.abc import Callable
from datetime import date, timedelta


def populate(write: Callable) -> None:
    today = date.today()

    def ago(days: int) -> str:
        return (today - timedelta(days=days)).isoformat()

    names = [
        "Alya Pelangi",
        "Bima Awan",
        "Citra Mentari",
        "Daffa Samudra",
        "Elin Bintang",
        "Farhan Langit",
        "Gita Embun",
        "Hana Senja",
        "Irfan Pagi",
        "Jihan Bulan",
        "Kania Surya",
        "Luthfi Hujan",
        "Mira Fajar",
        "Nico Kilau",
        "Olin Cahaya",
    ]
    courses = [
        "Matematika",
        "Bahasa Inggris",
        "Fisika",
        "Biologi",
        "Bahasa Indonesia",
        "Kimia",
        "Geografi",
        "Informatika",
    ]
    students = [
        write(
            "students",
            dict(
                code=f"S{i + 1:03}",
                name=name,
                phone=f"00000000{i:02}",
                birth=f"2010-{i % 12 + 1:02}-12",
                level="SMA",
                address=f"Kota Contoh, Blok {i + 1}",
                joined=ago(45 - i),
            ),
        )
        for i, name in enumerate(names)
    ]
    tutors = [
        write(
            "tutors",
            dict(
                code=f"T{i + 1:02}",
                name=name,
                phone=f"00000001{i:02}",
                specialty=field,
                email=f"tutor{i + 1}@example.com",
            ),
        )
        for i, (name, field) in enumerate(
            zip(
                ["Aruna Biru", "Bayu Purnama", "Dina Jingga", "Rama Rimba", "Sari Pustaka"],
                [
                    "Matematika & Fisika",
                    "Bahasa Inggris",
                    "Biologi & Kimia",
                    "Geografi & Informatika",
                    "Bahasa Indonesia",
                ],
                strict=True,
            )
        )
    ]
    subjects = [
        write(
            "subjects",
            dict(
                code=f"MP{i + 1:02}",
                name=name,
                level="SMA",
                tutor_id=tutors[[0, 1, 0, 2, 4, 2, 3, 3][i]],
                fee=200000 + i * 25000,
            ),
        )
        for i, name in enumerate(courses)
    ]
    for i in range(20):
        j = i % 8
        key = write(
            "enrollments",
            dict(
                student_id=students[i % 15],
                subject_id=subjects[j],
                registered=ago(19 - i),
                active=int(i != 1),
            ),
        )
        if i % 3:
            fee = 200000 + j * 25000
            write(
                "payments",
                dict(
                    enrollment_id=key,
                    amount=fee if i % 3 == 1 else 100000,
                    paid_on=ago((19 - i) // 3),
                    method="Transfer" if i % 2 else "Tunai",
                ),
            )
