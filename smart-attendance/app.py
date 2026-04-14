from flask import Flask, render_template, request, redirect
import mysql.connector
import qrcode
from datetime import datetime
import os

app = Flask(__name__)

# -------------------------------
# DATABASE CONNECTION
# -------------------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Gopesh@26",   # 🔴 replace with your MySQL password
    database="attendance_db"
)

cursor = db.cursor()

# -------------------------------
# HOME PAGE
# -------------------------------
@app.route('/')
def index():
    return render_template('index.html')

# -------------------------------
# LOGIN SYSTEM
# -------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        roll_no = request.form['roll_no']
        password = request.form['password']

        cursor.execute(
            "SELECT * FROM Students WHERE roll_no=%s AND password=%s",
            (roll_no, password)
        )
        user = cursor.fetchone()

        if user:
            return redirect(f"/dashboard/{user[0]}")
        else:
            return "❌ Invalid Login"

    return render_template('login.html')

# -------------------------------
# DASHBOARD
# -------------------------------
@app.route('/dashboard/<int:student_id>')
def dashboard(student_id):

    cursor.execute("""
        SELECT COUNT(*) FROM Attendance
        WHERE student_id=%s
    """, (student_id,))
    total = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM Attendance
        WHERE student_id=%s AND status='Present'
    """, (student_id,))
    present = cursor.fetchone()[0]

    percentage = (present / total * 100) if total > 0 else 0

    return render_template('dashboard.html',
                           total=total,
                           present=present,
                           percentage=round(percentage, 2),
                           student_id=student_id)

# -------------------------------
# GENERATE QR CODE
# -------------------------------
@app.route('/generate_qr')
def generate_qr():
    data = "course_id=1"

    img = qrcode.make(data)
    path = os.path.join("static", "qr.png")
    img.save(path)

    return render_template('admin.html', qr="qr.png")

# -------------------------------
# SCAN PAGE
# -------------------------------
@app.route('/scan')
def scan():
    student_id = request.args.get('student_id')
    return render_template('scan.html', student_id=student_id)

# -------------------------------
# MARK ATTENDANCE
# -------------------------------
@app.route('/mark', methods=['POST'])
def mark():
    student_id = request.form['student_id']
    course_id = request.form['course_id']

    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    # Prevent duplicate
    cursor.execute("""
        SELECT * FROM Attendance
        WHERE student_id=%s AND course_id=%s AND date=%s
    """, (student_id, course_id, date))

    if cursor.fetchone():
        return "⚠️ Attendance already marked!"

    # Insert attendance
    cursor.execute("""
        INSERT INTO Attendance (student_id, course_id, date, time, status)
        VALUES (%s, %s, %s, %s, %s)
    """, (student_id, course_id, date, time, "Present"))

    db.commit()

    return "✅ Attendance Marked!"

# -------------------------------
# VIEW DATA (OPTIONAL)
# -------------------------------
@app.route('/view')
def view():
    cursor.execute("SELECT * FROM Attendance")
    data = cursor.fetchall()
    return str(data)

# -------------------------------
# RUN APP
# -------------------------------
if __name__ == '__main__':
    app.run(debug=True)