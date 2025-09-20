import sqlite3

# Path to your SQLite database
db_path = r"C:\Users\verma\PycharmProjects\attendance2\attendance_project\db.sqlite3"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Check duplicate attendance entries
cursor.execute("""
SELECT student_id, subject_id, date, COUNT(*)
FROM attendance_app_attendance
GROUP BY student_id, subject_id, date
HAVING COUNT(*) > 1
""")
duplicates = cursor.fetchall()
print("Duplicate rows:", duplicates)

# Delete duplicate rows (keep only one)
cursor.execute("""
DELETE FROM attendance_app_attendance
WHERE rowid NOT IN (
    SELECT MIN(rowid)
    FROM attendance_app_attendance
    GROUP BY student_id, subject_id, date
)
""")

conn.commit()
conn.close()
print("Duplicate rows removed successfully!")
