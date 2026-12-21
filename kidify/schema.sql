CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT COLLATE NOCASE NOT NULL UNIQUE CHECK(length(trim(code))>0),
    name TEXT NOT NULL CHECK(length(trim(name))>0),
    phone TEXT NOT NULL,
    birth TEXT NOT NULL,
    level TEXT NOT NULL,
    address TEXT NOT NULL,
    joined TEXT NOT NULL CHECK(joined>birth)
);
CREATE TABLE IF NOT EXISTS tutors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT COLLATE NOCASE NOT NULL UNIQUE CHECK(length(trim(code))>0),
    name TEXT NOT NULL CHECK(length(trim(name))>0),
    phone TEXT NOT NULL,
    specialty TEXT NOT NULL,
    email TEXT COLLATE NOCASE NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT COLLATE NOCASE NOT NULL UNIQUE CHECK(length(trim(code))>0),
    name TEXT NOT NULL CHECK(length(trim(name))>0),
    level TEXT NOT NULL,
    tutor_id INTEGER NOT NULL REFERENCES tutors(id) ON DELETE RESTRICT,
    fee INTEGER NOT NULL CHECK(typeof(fee)='integer' AND fee BETWEEN 1 AND 999999999999)
);
CREATE TABLE IF NOT EXISTS enrollments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE RESTRICT,
    subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE RESTRICT,
    tutor_id INTEGER NOT NULL REFERENCES tutors(id) ON DELETE RESTRICT,
    registered TEXT NOT NULL,
    fee INTEGER NOT NULL CHECK(typeof(fee)='integer' AND fee BETWEEN 1 AND 999999999999),
    active INTEGER NOT NULL CHECK(active IN (0,1))
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active ON enrollments(student_id,subject_id) WHERE active=1;
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    enrollment_id INTEGER NOT NULL REFERENCES enrollments(id) ON DELETE RESTRICT,
    paid_on TEXT NOT NULL,
    amount INTEGER NOT NULL CHECK(typeof(amount)='integer' AND amount>0),
    method TEXT NOT NULL CHECK(method IN ('Tunai','Transfer'))
);
CREATE INDEX IF NOT EXISTS payment_account ON payments(enrollment_id);
CREATE INDEX IF NOT EXISTS payment_date ON payments(paid_on);
CREATE TRIGGER IF NOT EXISTS check_balance BEFORE INSERT ON payments
BEGIN
    SELECT RAISE(ABORT,'overpayment') WHERE NEW.amount >
        (SELECT fee FROM enrollments WHERE id=NEW.enrollment_id)
        - COALESCE((SELECT SUM(amount) FROM payments WHERE enrollment_id=NEW.enrollment_id),0);
END;
CREATE VIEW IF NOT EXISTS balances AS
SELECT e.*, s.name AS student, s.code AS nis, m.name AS subject, m.code AS subject_code,
       t.name AS tutor, e.fee-COALESCE(p.total,0) AS remaining,
       CASE WHEN p.total IS NULL THEN 'Belum Lunas' WHEN p.total=e.fee THEN 'Lunas'
            ELSE 'Sebagian' END AS status
FROM enrollments e JOIN students s ON e.student_id=s.id
JOIN subjects m ON e.subject_id=m.id JOIN tutors t ON e.tutor_id=t.id
LEFT JOIN (SELECT enrollment_id, SUM(amount) AS total FROM payments GROUP BY enrollment_id) p
ON e.id=p.enrollment_id;
