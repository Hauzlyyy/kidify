# Local storage

SQLite is initialized from [schema.sql](../kidify/schema.sql). Each application connection enables foreign keys. Dates are validated in Python and stored as ISO calendar dates. Money is stored as integer rupiah.

```mermaid
erDiagram
    STUDENTS ||--o{ ENROLLMENTS : joins
    TUTORS ||--o{ SUBJECTS : teaches
    TUTORS ||--o{ ENROLLMENTS : assigned
    SUBJECTS ||--o{ ENROLLMENTS : offers
    ENROLLMENTS ||--o{ PAYMENTS : receives
    STUDENTS {
        int id PK
        string code UK
        string name
        date birth
        string level
        string phone
        string address
        date joined
    }
    TUTORS {
        int id PK
        string code UK
        string name
        string specialty
        string phone
        string email UK
    }
    SUBJECTS {
        int id PK
        string code UK
        string name
        string level
        int tutor_id FK
        int fee
    }
    ENROLLMENTS {
        int id PK
        int student_id FK
        int subject_id FK
        int tutor_id FK
        date registered
        int fee
        int active
    }
    PAYMENTS {
        int id PK
        int enrollment_id FK
        date paid_on
        int amount
        string method
    }
```

## Enrollment history

A partial unique index covers active student and subject pairs. A new enrollment copies the subject fee and tutor ID. Editing the subject catalog leaves earlier assignments intact. Switching an unpaid enrollment to another subject takes a new snapshot. Once the first payment is recorded, only the active flag may change. Deactivation leaves the outstanding balance collectible. The app blocks deletion of referenced records.

## Ledger

Each write starts with `BEGIN IMMEDIATE`. A payment must be positive, dated between registration and today, and no greater than the outstanding balance. A database trigger also checks overpayment on insert. An exception rolls back the transaction.

The `balances` view subtracts the sum of installments from the enrollment fee. For a Rp150.000 fee the ledger evolves as follows.

| Received so far | Remaining | Current status |
| ---: | ---: | --- |
| Rp0 | Rp150.000 | Belum Lunas |
| Rp50.000 | Rp100.000 | Sebagian |
| Rp150.000 | Rp0 | Lunas |

The payment screen includes a placeholder row for each wholly unpaid account when no dates are selected. Date filters are inclusive. CSV payment exports contain actual transactions only. Each installment shows the **current** balance and status for its entire enrollment, even with a date filter. Sum the payment amount column for receipts. Adding balances across installments would count the same account more than once.

## Files and privacy

The Windows data directory is `%LOCALAPPDATA%\Kidify`. The fallback is `~/.local/share/Kidify`. The database and local theme preference are separate. Backups use the SQLite online backup interface. Choose a new file for every backup and export. Store them in a protected location as they are unencrypted.

CSV uses a UTF-8 BOM, quoted fields and semicolons. Formula-like text gets a leading apostrophe. In Excel, import with **Data → From Text/CSV**, select the semicolon delimiter and set phone and identifier columns to text to preserve leading zeros.
