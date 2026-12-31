<p align="center"><img src="assets/logo.png" width="76" alt="Kidify"></p>

# Kidify

Aplikasi desktop luring untuk bimbingan belajar. Daftarkan siswa, tentukan tutor, dan pantau setiap cicilan dalam rupiah. Seluruh antarmuka menggunakan bahasa Indonesia.

[English](README.md) · [Bahasa Indonesia](README.id.md)

![Python](https://img.shields.io/badge/Python-3.11%2B-2563EB)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-6.0.0-2563EB)
![SQLite](https://img.shields.io/badge/SQLite-3-0369A1)
[![MIT](https://img.shields.io/badge/License-MIT-15803D)](LICENSE)
[![Tests](https://github.com/Hauzlyyy/kidify/actions/workflows/tests.yml/badge.svg)](https://github.com/Hauzlyyy/kidify/actions/workflows/tests.yml)

## Pratinjau aplikasi

![Dashboard](docs/screenshots/dashboard-light.png)

[Mode gelap](docs/screenshots/dashboard-dark.png) · [Siswa](docs/screenshots/students.png) · [Tutor](docs/screenshots/tutors.png) · [Mata pelajaran](docs/screenshots/subjects.png) · [Pendaftaran](docs/screenshots/enrollments.png) · [Pembayaran](docs/screenshots/payments.png) · [Formulir siswa](docs/screenshots/add-student.png) · [Laporan](docs/screenshots/reports.png) · [Pengaturan](docs/screenshots/settings.png)

## Fitur

- Lihat penerimaan bulan ini, sisa tagihan, dan aktivitas terakhir.
- Cari, tambah, ubah, dan hapus siswa, tutor, serta mata pelajaran. Data yang masih dirujuk dilindungi.
- Daftarkan siswa dengan tarif dan tutor saat itu. Satu siswa hanya boleh memiliki satu pendaftaran aktif per mata pelajaran.
- Catat pembayaran tunai atau transfer, termasuk cicilan. Saring riwayat menurut status terkini dan tanggal pembayaran.
- Ekspor lima laporan CSV, cadangkan SQLite, dan pilih tema terang, gelap, atau sistem.

## Teknologi

Python 3.11+ · CustomTkinter · Tkinter/ttk · SQLite (sqlite3) · Pillow · unittest · Ruff

## Pemrograman berorientasi objek

Student dan Tutor mewarisi kelas abstrak Person. School memvalidasi perubahan dan menggunakan objek Database. KidifyApp mengatur tampilan. Lihat [diagram kelas dan contoh](docs/oop.md).

## Struktur proyek

```text
main.py
kidify/
  app.py  dashboard.py  forms.py  widgets.py  icons.py
  models.py  services.py  database.py  schema.sql  config.py
assets/
docs/
scripts/seed_demo.py
tests/
```

## Instalasi

Di Windows, pasang Git dan Python 3.14 dengan Tk serta peluncur Python. Jalankan perintah berikut di PowerShell. Pemanggilan Python dari lingkungan virtual juga bekerja saat aktivasi skrip dibatasi.

```powershell
git clone https://github.com/Hauzlyyy/kidify.git
cd kidify
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Menjalankan aplikasi

```powershell
.\.venv\Scripts\python.exe main.py
```

Mulai dari **Data Tutor** dan **Data Siswa**, lalu tambahkan **Mata Pelajaran** dan **Pendaftaran**. Buka **Pembayaran** untuk mencatat cicilan pertama. Isi tanggal dalam format TTTT-BB-HH dan nominal dalam rupiah bulat, misalnya 150000. Tekan Enter untuk menyimpan atau Esc untuk membatalkan formulir.

## Data demo

Pilih **Pengaturan → Buat data demo** atau jalankan perintah berikut. Skrip hanya mengisi database kosong dengan 15 siswa fiktif, 5 tutor, 8 mata pelajaran, 20 pendaftaran, dan 13 pembayaran. Data demo menetap seperti data biasa. Gunakan profil Windows terpisah untuk uji coba sementara.

```powershell
.\.venv\Scripts\python.exe -m scripts.seed_demo
```

## Ringkasan database

```mermaid
erDiagram
    STUDENTS ||--o{ ENROLLMENTS : joins
    TUTORS ||--o{ SUBJECTS : teaches
    TUTORS ||--o{ ENROLLMENTS : assigned
    SUBJECTS ||--o{ ENROLLMENTS : offers
    ENROLLMENTS ||--o{ PAYMENTS : receives
```

Kidify membuat `%LOCALAPPDATA%\Kidify\kidify.db` saat pertama dijalankan. Pilih **Pengaturan → Cadangkan** dan gunakan nama berkas baru. Jaga kerahasiaan cadangan dan CSV. [Skema dan aturan pembayaran](docs/database.md).

### Membaca ekspor pembayaran

Saat mengimpor CSV, pilih titik koma sebagai pemisah. Atur nomor telepon dan kode seperti **NIS** sebagai teks agar angka nol di awal tetap terbaca.

Misalnya, siswa mencicil tagihan Rp150.000 sebanyak dua kali, yaitu Rp50.000 dan Rp25.000. Jumlahkan kolom **Nominal** untuk mendapatkan penerimaan Rp75.000. Kedua baris menampilkan **Sisa kini** yang sama, yaitu Rp75.000. Hitung sisa itu sekali per **ID daftar**, termasuk saat memakai filter tanggal. Pendaftaran tanpa pembayaran belum muncul di CSV ini. Lihat [contoh perhitungan](docs/database.md#ledger).

## Pengujian

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.gui
```

Perintah terakhir membuka jendela nyata dan memerlukan desktop. Pengujian memakai database sementara. CI hanya menjalankan pengujian tanpa antarmuka.

## Penulis

[Ega Maulana Arda Saputra](https://github.com/Hauzlyyy) · Proyek portofolio pribadi yang dikembangkan ulang secara mandiri

## Lisensi

[MIT](LICENSE) © 2026 Ega Maulana Arda Saputra
