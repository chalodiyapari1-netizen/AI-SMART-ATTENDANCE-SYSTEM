import sqlite3
from datetime import datetime

DB_FILE = "face_attendance.db"


def create_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Table 1: face scans (5 scan records, with time, name, enroll no, department)
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS face_scans (
            scan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            enroll_no TEXT NOT NULL,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            scan_time TEXT NOT NULL,
            note TEXT
        )
        """
    )

    # Table 2: student profiles or departments
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            enroll_no TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            registered_at TEXT NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()
    print(f"Database '{DB_FILE}' and tables created successfully.")


def add_student(enroll_no: str, name: str, department: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO students (enroll_no, name, department, registered_at) VALUES (?, ?, ?, ?)",
        (enroll_no, name, department, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def add_scan(enroll_no: str, name: str, department: str, scan_time: str = None, note: str = None):
    if scan_time is None:
        scan_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO face_scans (enroll_no, name, department, scan_time, note) VALUES (?, ?, ?, ?, ?)",
        (enroll_no, name, department, scan_time, note),
    )
    conn.commit()
    conn.close()


def get_scans_for_enroll(enroll_no: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT scan_id, enroll_no, name, department, scan_time, note FROM face_scans WHERE enroll_no = ? ORDER BY scan_time",
        (enroll_no,),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def insert_sample_data():
    sample_students = [
        ("101", "Bansi", "Computer Science"),

    ]

    for enroll_no, name, department in sample_students:
        add_student(enroll_no, name, department)

    sample_scans = [
        ("101", "Bansi", "Computer Science", "2026-05-16 09:00:01", "Scan 1"),
        ("101", "Bansi", "Computer Science", "2026-05-16 09:05:15", "Scan 2"),
        ("101", "Bansi", "Computer Science", "2026-05-16 09:10:22", "Scan 3"),
        ("101", "Bansi", "Computer Science", "2026-05-16 09:15:38", "Scan 4"),
        ("101", "Bansi", "Computer Science", "2026-05-16 09:20:45", "Scan 5"),
    ]
    

    for enroll_no, name, department, scan_time, note in sample_scans:
        add_scan(enroll_no, name, department, scan_time, note)

    print("Inserted 5 face scan records for one person.")


def print_scans_for_enroll(enroll_no: str):
    rows = get_scans_for_enroll(enroll_no)
    if not rows:
        print(f"No scans found for enroll no {enroll_no}.")
        return

    print(f"\nFace scan history for enroll no {enroll_no}:")
    for scan_id, enroll_no, name, department, scan_time, note in rows:
        print(f"{scan_id}: {name} ({enroll_no}) | {department} | {scan_time} | {note}")


if __name__ == "__main__":
    create_database()
    insert_sample_data()
    print_scans_for_enroll("101")
    print("\nUse 'face_attendance.db' with tables: face_scans and students.")
