import sqlite3
import csv
from datetime import datetime

DB_FILE = "face_attendance.db"
ATTENDANCE_FILE = "attendance.csv"

def get_all_students():
    """Get all registered students"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT enroll_no, name, department FROM students ORDER BY enroll_no")
    students = cursor.fetchall()
    conn.close()
    return students

def get_present_students_for_date(date_str):
    """Get students marked present on a specific date"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT DISTINCT name FROM face_scans WHERE DATE(scan_time) = ? ORDER BY name",
        (date_str,)
    )
    present = set([row[0] for row in cursor.fetchall()])
    conn.close()
    return present

def show_today_attendance():
    """Show today's attendance report"""
    today = datetime.now().strftime("%Y-%m-%d")
    students = get_all_students()
    present_set = get_present_students_for_date(today)
    
    print("\n" + "="*120)
    print(f"{'ATTENDANCE REPORT - DATE: ' + today:<120}")
    print("="*120)
    print(f"{'Enroll No':<15} {'Student Name':<25} {'Department':<40} {'Status':<20}")
    print("-"*120)
    
    present_count = 0
    absent_count = 0
    
    for enroll_no, name, department in students:
        if name in present_set:
            status = "PRESENT ✓"
            present_count += 1
        else:
            status = "ABSENT ✗"
            absent_count += 1
        
        print(f"{enroll_no:<15} {name:<25} {department:<40} {status:<20}")
    
    print("-"*120)
    print(f"Total Students: {len(students)} | Present: {present_count} | Absent: {absent_count}")
    print("="*120 + "\n")

def show_all_dates_attendance():
    """Show attendance for all available dates"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT DATE(scan_time) as date FROM face_scans ORDER BY date DESC")
    dates = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    if not dates:
        print("No attendance records found!")
        return
    
    for date_str in dates:
        show_attendance_for_date(date_str)

def show_attendance_for_date(date_str):
    """Show attendance report for a specific date"""
    students = get_all_students()
    present_set = get_present_students_for_date(date_str)
    
    if not students:
        print("No students registered!")
        return
    
    print("\n" + "="*120)
    print(f"{'ATTENDANCE REPORT - DATE: ' + date_str:<120}")
    print("="*120)
    print(f"{'Enroll No':<15} {'Student Name':<25} {'Department':<40} {'Status':<20}")
    print("-"*120)
    
    present_count = 0
    
    for enroll_no, name, department in students:
        if name in present_set:
            status = "PRESENT ✓"
            present_count += 1
        else:
            status = "ABSENT ✗"
        
        print(f"{enroll_no:<15} {name:<25} {department:<40} {status:<20}")
    
    print("-"*120)
    print(f"Total Present: {present_count} / {len(students)}")
    print("="*120 + "\n")

def show_attendance_by_time_range(date_str, start_time, end_time):
    """Show attendance for a specific date and time range (HH:MM:SS)"""
    students = get_all_students()
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT DISTINCT name FROM face_scans WHERE DATE(scan_time) = ? AND time(scan_time) BETWEEN ? AND ? ORDER BY name",
        (date_str, start_time, end_time),
    )
    present_set = set([row[0] for row in cursor.fetchall()])
    conn.close()

    if not students:
        print("No students registered!")
        return

    print("\n" + "="*120)
    print(f"{'ATTENDANCE REPORT - DATE: ' + date_str + ' | ' + start_time + ' - ' + end_time :<120}")
    print("="*120)
    print(f"{'Enroll No':<15} {'Student Name':<25} {'Department':<40} {'Status':<20}")
    print("-"*120)

    present_count = 0

    for enroll_no, name, department in students:
        if name in present_set:
            status = "PRESENT ✓"
            present_count += 1
        else:
            status = "ABSENT ✗"

        print(f"{enroll_no:<15} {name:<25} {department:<40} {status:<20}")

    print("-"*120)
    print(f"Total Present: {present_count} / {len(students)}")
    print("="*120 + "\n")

def show_csv_data():
    """Show raw attendance CSV data"""
    print("\n" + "="*80)
    print(f"{'RAW ATTENDANCE DATA FROM CSV':<80}")
    print("="*80)
    print(f"{'Name':<20} {'Date':<20} {'Time':<20}")
    print("-"*80)
    
    try:
        with open(ATTENDANCE_FILE, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)  # Skip header
            for row in reader:
                if len(row) >= 3:
                    name = row[0].strip()
                    date = row[1].strip()
                    time = row[2].strip()
                    print(f"{name:<20} {date:<20} {time:<20}")
    except FileNotFoundError:
        print(f"File {ATTENDANCE_FILE} not found!")
    
    print("="*80 + "\n")

def show_all_attendance_with_timestamps():
    """Show every attendance scan with timestamps"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT enroll_no, name, department, scan_time, note FROM face_scans ORDER BY scan_time"
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No attendance records found!")
        return

    print("\n" + "="*120)
    print(f"{'ALL ATTENDANCE RECORDS WITH TIMESTAMPS':<120}")
    print("="*120)
    print(f"{'Scan Time':<20} {'Enroll No':<12} {'Student Name':<25} {'Department':<30} {'Note':<20}")
    print("-"*120)

    for enroll_no, name, department, scan_time, note in rows:
        print(f"{scan_time:<20} {enroll_no:<12} {name:<25} {department:<30} {note or '' :<20}")

    print("="*120 + "\n")

def main_menu():
    """Show main menu"""
    while True:
        print("\n" + "="*80)
        print("ATTENDANCE MANAGEMENT SYSTEM")
        print("="*80)
        print("1. Show Today's Attendance")
        print("2. Show Attendance for Specific Date")
        print("3. Show Attendance for Date + Time Range")
        print("4. Show All Attendance Records (History)")
        print("5. Show Raw CSV Data")
        print("6. Show All Attendance with Timestamps")
        print("7. Exit")
        print("-"*80)

        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            show_today_attendance()
        elif choice == "2":
            date_input = input("Enter date (YYYY-MM-DD): ").strip()
            try:
                datetime.strptime(date_input, "%Y-%m-%d")
                show_attendance_for_date(date_input)
            except ValueError:
                print("Invalid date format! Use YYYY-MM-DD")
        elif choice == "3":
            date_input = input("Enter date (YYYY-MM-DD): ").strip()
            start_time = input("Start time (HH:MM or HH:MM:SS): ").strip()
            end_time = input("End time (HH:MM or HH:MM:SS): ").strip()
            try:
                datetime.strptime(date_input, "%Y-%m-%d")
                # normalize times to HH:MM:SS
                def norm(t):
                    parts = t.split(":")
                    if len(parts) == 2:
                        return f"{parts[0].zfill(2)}:{parts[1].zfill(2)}:00"
                    if len(parts) == 3:
                        return f"{parts[0].zfill(2)}:{parts[1].zfill(2)}:{parts[2].zfill(2)}"
                    raise ValueError

                s = norm(start_time)
                e = norm(end_time)
                show_attendance_by_time_range(date_input, s, e)
            except ValueError:
                print("Invalid date or time format! Date: YYYY-MM-DD, Time: HH:MM or HH:MM:SS")
        elif choice == "4":
            show_all_dates_attendance()
        elif choice == "5":
            show_csv_data()
        elif choice == "6":
            show_all_attendance_with_timestamps()
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid choice! Please try again.")

if __name__ == "__main__":
    main_menu()
