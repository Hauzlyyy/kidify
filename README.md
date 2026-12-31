<p align="center"><img src="assets/logo.png" width="76" alt="Kidify"></p>

# Kidify

An offline desktop app for tutoring centers. Register students, assign tutors and track each installment in Indonesian rupiah. The interface is in Indonesian.

[English](README.md) · [Bahasa Indonesia](README.id.md)

![Python](https://img.shields.io/badge/Python-3.11%2B-2563EB)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-6.0.0-2563EB)
![SQLite](https://img.shields.io/badge/SQLite-3-0369A1)
[![MIT](https://img.shields.io/badge/License-MIT-15803D)](LICENSE)
[![Tests](https://github.com/Hauzlyyy/kidify/actions/workflows/tests.yml/badge.svg)](https://github.com/Hauzlyyy/kidify/actions/workflows/tests.yml)

## Application preview

![Dashboard](docs/screenshots/dashboard-light.png)

[Dark mode](docs/screenshots/dashboard-dark.png) · [Students](docs/screenshots/students.png) · [Tutors](docs/screenshots/tutors.png) · [Subjects](docs/screenshots/subjects.png) · [Enrollments](docs/screenshots/enrollments.png) · [Payments](docs/screenshots/payments.png) · [Student form](docs/screenshots/add-student.png) · [Reports](docs/screenshots/reports.png) · [Settings](docs/screenshots/settings.png)

## Features

- See this month's receipts, outstanding balances and recent activity.
- Search, add, edit and remove students, tutors and subjects. Referenced records are protected.
- Enroll students with the current fee and tutor. Only one active enrollment per student and subject is allowed.
- Record cash or bank transfers, including installments. Filter the ledger by current status and payment date.
- Export five CSV reports, back up SQLite and switch between light, dark and system themes.

## Technology stack

Python 3.11+ · CustomTkinter · Tkinter/ttk · SQLite (sqlite3) · Pillow · unittest · Ruff

## Object-oriented design

Student and Tutor specialize the abstract Person class. School validates changes and composes a Database instance. KidifyApp coordinates the views. See the [class diagram and examples](docs/oop.md).

## Project structure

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

## Installation

On Windows, install Git and Python 3.14 with Tk and the Python launcher. In PowerShell, run the following commands. Using the virtual environment directly also works when script activation is restricted.

```powershell
git clone https://github.com/Hauzlyyy/kidify.git
cd kidify
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Running the application

```powershell
.\.venv\Scripts\python.exe main.py
```

Start with **Data Tutor** and **Data Siswa**, then add a **Mata Pelajaran** and a **Pendaftaran**. Use **Pembayaran** to record the first installment. Enter dates as YYYY-MM-DD and amounts as whole rupiah, for example 150000. Press Enter to save or Esc to cancel a form.

## Demo data

Choose **Pengaturan → Buat data demo** or run the command below. The seed inserts 15 fictional students, 5 tutors, 8 subjects, 20 enrollments and 13 payments only into an empty database. It persists like ordinary data. Use a separate Windows profile for a disposable trial.

```powershell
.\.venv\Scripts\python.exe -m scripts.seed_demo
```

## Database overview

```mermaid
erDiagram
    STUDENTS ||--o{ ENROLLMENTS : joins
    TUTORS ||--o{ SUBJECTS : teaches
    TUTORS ||--o{ ENROLLMENTS : assigned
    SUBJECTS ||--o{ ENROLLMENTS : offers
    ENROLLMENTS ||--o{ PAYMENTS : receives
```

Kidify creates `%LOCALAPPDATA%\Kidify\kidify.db` on first launch. Use **Pengaturan → Cadangkan** and choose a new filename. Keep backups and CSV files private. [Schema and payment rules](docs/database.md).

### Reading a payment export

Import the CSV with a semicolon delimiter. Set phone numbers and identifiers such as **NIS** to text to keep leading zeros.

For a Rp150,000 enrollment, payments of Rp50,000 and Rp25,000 produce two rows. Sum **Nominal** to get Rp75,000 in receipts. Both rows show the same **Sisa kini** of Rp75,000. Count this balance once per **ID daftar**, even when filtering by date. Enrollments with no payments have no rows in this export. See the [ledger example](docs/database.md#ledger).

## Testing

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.gui
```

The last command opens real windows and requires a desktop. Tests use temporary databases. CI runs the headless tests only.

## Author

[Ega Maulana Arda Saputra](https://github.com/Hauzlyyy) · Independent personal portfolio project

## License

[MIT](LICENSE) © 2026 Ega Maulana Arda Saputra
