import argparse
import cv2
import os
import sqlite3
import sys
from datetime import datetime
from camera_utils import open_camera, list_available_cameras

DB_FILE = "face_attendance.db"
ATTENDANCE_FILE = os.path.join(os.path.dirname(__file__), "attendance.csv")

# Load model
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("trainer.yml")

# Face detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# ID → Student profile
students = {
    1: {"name": "Bansi", "enroll_no": "101", "department": "Computer Science"},
    2: {"name": "Trusha", "enroll_no": "102", "department": "Information Technology"},
    3: {"name": "Keyuri", "enroll_no": "103", "department": "Electronics"},
    4: {"name": "Pari", "enroll_no": "104", "department": "Mechanical"},
}


def init_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS students (
            enroll_no TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            registered_at TEXT NOT NULL
        )'''
    )
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS face_scans (
            scan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            enroll_no TEXT NOT NULL,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            scan_time TEXT NOT NULL,
            note TEXT
        )'''
    )
    conn.commit()
    conn.close()


def ensure_attendance_file():
    if not os.path.exists(ATTENDANCE_FILE) or os.path.getsize(ATTENDANCE_FILE) == 0:
        with open(ATTENDANCE_FILE, "w", encoding="utf-8") as f:
            f.write("Name,Date,Time")


def append_attendance(name: str, date_string: str, time_string: str) -> bool:
    """Write attendance to CSV file with retry logic."""
    max_retries = 3
    retry_delay = 0.5  # seconds
    
    for attempt in range(max_retries):
        try:
            with open(ATTENDANCE_FILE, "a", encoding="utf-8") as f:
                f.write(f"{name},{date_string},{time_string}\n")
            return True
        except PermissionError as error:
            if attempt < max_retries - 1:
                print(f"File locked, retrying... (attempt {attempt + 1}/{max_retries})")
                import time
                time.sleep(retry_delay)
            else:
                print(f"❌ Cannot write to {ATTENDANCE_FILE}: {error}")
                print("   Make sure attendance.csv is not open in Excel or OneDrive is not syncing it.")
                return False
        except Exception as error:
            print(f"❌ Error writing to attendance file: {error}")
            return False
    
    return False


def add_student(enroll_no: str, name: str, department: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO students (enroll_no, name, department, registered_at) VALUES (?, ?, ?, ?)",
        (enroll_no, name, department, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def add_scan(enroll_no: str, name: str, department: str, scan_time: str = None, note: str = "Face scan"):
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
    return scan_time


def get_last_five_scans(enroll_no: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT scan_id, enroll_no, name, department, scan_time, note FROM face_scans WHERE enroll_no = ? ORDER BY scan_time DESC LIMIT 5",
        (enroll_no,),
    )
    rows = cursor.fetchall()
    conn.close()
    return list(reversed(rows))


def parse_args():
    parser = argparse.ArgumentParser(description="Run face recognition attendance with a selected webcam.")
    parser.add_argument(
        "-d",
        "--device",
        type=int,
        default=0,
        help="Preferred camera device index (default 0).",
    )
    parser.add_argument(
        "-m",
        "--max-devices",
        type=int,
        default=4,
        help="Maximum camera index to scan for a working device.",
    )
    parser.add_argument(
        "--list-cameras",
        action="store_true",
        help="List available camera indexes and exit.",
    )
    return parser.parse_args()


init_database()
ensure_attendance_file()

args = parse_args()
if args.list_cameras:
    available = list_available_cameras(args.max_devices)
    print("Available camera indexes:", available)
    sys.exit(0)

cam, used_device = open_camera(args.device, args.max_devices)
if cam is None:
    print(f"Unable to open any camera. Tried device indexes 0 through {args.max_devices}.")
    sys.exit(1)

print(f"Using camera device {used_device}")

person_detections = {}
attendance_marked = {}

while True:
    ret, img = cam.read()
    if not ret:
        continue

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.2, 6)

    for (x, y, w, h) in faces:
        _id, confidence = recognizer.predict(gray[y:y+h, x:x+w])
        student = students.get(_id)

        if confidence < 60 and student:
            name = student["name"]
            enroll_no = student["enroll_no"]
            department = student["department"]
        else:
            name = "Unknown"
            enroll_no = None
            department = None

        if name != "Unknown":
            now = datetime.now()
            today = now.date()
            add_student(enroll_no, name, department)

            detections = person_detections.get(name, [])
            if detections and detections[-1].date() != today:
                detections = []

            if not detections or (now - detections[-1]).total_seconds() > 5:
                detections.append(now)
                scan_time = now.strftime("%Y-%m-%d %H:%M:%S")
                add_scan(enroll_no, name, department, scan_time)
                print(f"DB scan stored: {name} | {enroll_no} | {department} | {scan_time} | Detections: {len(detections)}/5")

            person_detections[name] = detections

            if attendance_marked.get(name) != today and len(detections) >= 5:
                date_string = now.strftime("%d-%m-%Y")
                time_string = now.strftime("%H:%M:%S")
                print(f"💾 Writing attendance for {name}: {len(detections)} detections")
                if append_attendance(name, date_string, time_string):
                    attendance_marked[name] = today
                    print("✅ Attendance marked for", name)
                else:
                    print("⚠️ Attendance not saved because file access failed.")
                last_scans = get_last_five_scans(enroll_no)
                print(f"Last 5 scans for {name} (enroll {enroll_no}):")
                for scan_id, e_no, s_name, dept, s_time, note in last_scans:
                    print(f"{scan_id}: {s_name} | {e_no} | {dept} | {s_time} | {note}")
                detections.clear()
                person_detections[name] = detections

        cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.putText(img, name, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Smart Attendance System", img)
    if cv2.waitKey(1) == ord('q'):
        break

cam.release()
cv2.destroyAllWindows()
