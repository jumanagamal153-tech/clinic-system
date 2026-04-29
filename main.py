from flask import Flask, request, redirect, session
import mysql.connector
import bcrypt

app = Flask(__name__)
app.secret_key = "secret123"
# test
# -----------------------------
# Database Connection
# -----------------------------
import os

if os.environ.get("DB_HOST"):
    # 🟣 Render
    db = mysql.connector.connect(
        host=os.environ.get("DB_HOST"),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASS"),
        database=os.environ.get("DB_NAME")
    )
else:
    # 🟢 Local
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="clinic_system"
    )

# -----------------------------
# LOGIN PAGE
# -----------------------------
@app.route("/", methods=["GET"])
def login_page():
    return """
    <html>
    <head>

    <!-- Bootstrap -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">

    <!-- Icons -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">

    <!-- Animation -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css"/>

    <style>

    body {
        background: linear-gradient(135deg, #ffc0cb, #e6b3ff);
        font-family: Arial;
    }

    .login-box {
        width: 400px;
        margin: auto;
        margin-top: 100px;
        padding: 30px;
        background: #ffe6f0;
        border-radius: 20px;
        box-shadow: 0px 5px 20px rgba(0,0,0,0.2);
    }

    h2 {
        color: #6a0dad;
        text-align: center;
        margin-bottom: 20px;
    }

    .btn-main {
        background: #ff66b2;
        color: white;
        border: none;
    }

    .btn-main:hover {
        background: #e60073;
    }

    .dark-mode {
        background: #1e1e2f !important;
        color: white;
    }

    .dark-mode .login-box {
        background: #2c2c3a;
    }

    </style>

    </head>

    <body>

    <div class="login-box animate__animated animate__zoomIn">

        <h2>💗 Clinic Login</h2>

        <form method="POST" action="/login">

            <div class="mb-3">
                <input type="text" name="username" class="form-control" placeholder="👤 Username" required>
            </div>

            <div class="mb-3">
                <input type="password" name="password" class="form-control" placeholder="🔒 Password" required>
            </div>

            <button type="submit" class="btn btn-main w-100">
                <i class="fas fa-sign-in-alt"></i> Login
            </button>

        </form>

        <div class="text-center mt-3">
            <button onclick="toggleDark()" class="btn btn-dark btn-sm">
                🌙 Dark Mode
            </button>
        </div>

    </div>

    <script>
    function toggleDark() {
        document.body.classList.toggle("dark-mode");
    }
    </script>

    </body>
    </html>
    """

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    cursor = db.cursor()

    # نجيب الباسورد المشفر
    cursor.execute("SELECT password FROM users WHERE username=%s", (username,))
    user = cursor.fetchone()

    if user:
        stored_password = user[0]

        # لو مش bytes نحوله
        if isinstance(stored_password, str):
            stored_password = stored_password.encode()

        if bcrypt.checkpw(password.encode(), stored_password):
            session["user"] = username
            return redirect("/dashboard")
        else:
            return "Wrong password ❌"
    else:
        return "User not found ❌"
    # -----------------------------
# LOGOUT
# -----------------------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")

# -----------------------------
# DASHBOARD
# -----------------------------
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    cursor = db.cursor()

    search = request.args.get("search")

    if search:
        query = """
        SELECT DISTINCT patients.id, patients.name, patients.phone, services.name, visits.amount_paid, visits.date
        FROM visits
        JOIN patients ON visits.patient_id = patients.id
        JOIN services ON visits.service_id = services.id
        WHERE patients.phone = %s
        ORDER BY visits.date DESC
        """
        cursor.execute(query, (search,))
    else:
        query = """
        SELECT patients.id, patients.name, patients.phone, services.name, visits.amount_paid, visits.date
        FROM visits
        JOIN patients ON visits.patient_id = patients.id
        JOIN services ON visits.service_id = services.id
        ORDER BY visits.date DESC
        """
        cursor.execute(query)

    data = cursor.fetchall()

    rows = ""
    total_income = 0
    counter = 1

    for d in data:
        total_income += d[4]
        rows += f"""
        <tr>
            <td>{counter}</td>
            <td><a href="/patient/{d[0]}">{d[1]}</a></td> 
            <td>{d[2]}</td>
            <td>{d[3]}</td>
            <td>{d[4]}</td>
            <td>{d[5]}</td>
            <td>
                <a href="/delete_patient/{d[0]}" 
                   onclick="return confirm('Are you sure?')" 
                   class="btn btn-danger btn-sm">
                   Delete
                </a>
            </td>
        </tr>
        """
        counter += 1

    return f"""
    <html>
    <head>

    <meta name="viewport" content="width=device-width, initial-scale=1">

    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css"/>

    <style>

    body {{
        background: linear-gradient(135deg, #ffc0cb, #e6b3ff);
        font-family: Arial;
    }}

    h2 {{
        color: #6a0dad;
        font-weight: bold;
    }}

    .card-custom {{
        background: #ffe6f0;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0px 5px 20px rgba(0,0,0,0.2);
    }}

    /* 🔥 Mobile Buttons */
    .btn-main {{
        background: #ff66b2;
        color: white;
        border: none;
        margin: 5px;
        width: 100%;
    }}

    .btn-main:hover {{
        background: #e60073;
    }}

    /* 🔥 Grid للأزرار */
    .btn-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 10px;
    }}

    table {{
        background: white;
        border-radius: 10px;
    }}

    th {{
        background: #cc66ff;
        color: white;
    }}

    /* 🔥 يخلي الجدول scroll */
    .table-container {{
        overflow-x: auto;
    }}

    .dark-mode {{
        background: #1e1e2f !important;
        color: white;
    }}

    .dark-mode .card-custom {{
        background: #2c2c3a;
    }}

    .dark-mode table {{
        background: #2c2c3a;
        color: white;
    }}

    </style>

    </head>

    <body>

    <div class="container mt-4">

        <h2 class="text-center animate__animated animate__fadeInDown">
            💊 Clinic Dashboard
        </h2>

        <!-- 🔥 Buttons -->
        <div class="btn-grid mb-3">

            <a href="/add_patient" class="btn btn-main">
                <i class="fas fa-user-plus"></i> Add Patient
            </a>

            <a href="/appointments" class="btn btn-main">
                📅 Appointments
            </a>

            <a href="/attendance" class="btn btn-main">
                👩‍⚕️ Attendance
            </a>

            <a href="/daily_report" class="btn btn-main">
                📊 Daily
            </a>

            <a href="/monthly_report" class="btn btn-main">
                📊 Monthly
            </a>

            <a href="/doctor_report" class="btn btn-main">
                👩‍⚕️ Doctors
            </a>

            <a href="/logout" class="btn btn-danger">
                🚪 Logout
            </a>

            <button onclick="toggleDark()" class="btn btn-dark">
                🌙 Dark
            </button>

        </div>

        <!-- 🔍 Search -->
        <form method="GET" action="/dashboard" class="text-center mb-4">
            <input type="text" name="search" class="form-control mb-2" placeholder="🔍 Search by phone">
            <button type="submit" class="btn btn-main">
                <i class="fas fa-search"></i> Search
            </button>
        </form>

        <!-- 💰 Income -->
        <div class="card-custom text-center mb-4">
            💰 Total Income: {total_income} EGP
        </div>

        <!-- 📊 Table -->
        <div class="table-container">
            <table class="table text-center">
                <tr>
                    <th>#</th>
                    <th>Patient</th>
                    <th>Phone</th>
                    <th>Service</th>
                    <th>Paid</th>
                    <th>Date</th>
                    <th>Action</th>
                </tr>

                {rows}

            </table>
        </div>

    </div>

    <script>
    function toggleDark() {{
        document.body.classList.toggle("dark-mode");
    }}
    </script>

    </body>
    </html>
    """

# -----------------------------
# ADD PATIENT FORM
# -----------------------------
@app.route("/add_patient", methods=["GET"])
def form():

    if "user" not in session:
        return redirect("/")

    cursor = db.cursor()
    cursor.execute("SELECT id, name FROM services")
    services = cursor.fetchall()

    options = ""
    for s in services:
        options += f'<option value="{s[0]}">{s[1]}</option>'

    return f"""
    <html>
    <head>

    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css"/>

    <style>
    body {{
        background: linear-gradient(135deg, #ffc0cb, #e6b3ff);
        font-family: Arial;
    }}

    .box {{
        width: 450px;
        margin: auto;
        margin-top: 60px;
        padding: 25px;
        background: #ffe6f0;
        border-radius: 20px;
        box-shadow: 0px 5px 20px rgba(0,0,0,0.2);
    }}

    h2 {{
        color: #6a0dad;
        text-align: center;
    }}

    .btn-main {{
        background: #ff66b2;
        color: white;
        border: none;
    }}

    .btn-main:hover {{
        background: #e60073;
    }}

    .dark-mode {{
        background: #1e1e2f !important;
        color: white;
    }}

    .dark-mode .box {{
        background: #2c2c3a;
    }}
    </style>

    </head>

    <body>

    <div class="box animate__animated animate__fadeInUp">

        <h2>💗 Add Patient</h2>

        <form method="POST" action="/add_patient">

            <input type="text" name="name" class="form-control mb-2" placeholder="👤 Patient Name" required>

            <input type="text" name="phone" class="form-control mb-2" placeholder="📞 Phone" required>

            <input type="text" name="address" class="form-control mb-2" placeholder="📍 Address" required>

            <select name="service_id" class="form-control mb-2" required>
                <option value="">Select Service</option>
                {options}
            </select>

            <input type="number" name="amount" class="form-control mb-3" placeholder="💰 Amount Paid" required>

            <button class="btn btn-main w-100">
                <i class="fas fa-save"></i> Save
            </button>

        </form>

        <div class="text-center mt-3">
            <a href="/dashboard" class="btn btn-secondary">⬅ Back</a>
        </div>

        <div class="text-center mt-2">
            <button onclick="toggleDark()" class="btn btn-dark btn-sm">🌙 Dark Mode</button>
        </div>

    </div>

    <script>
    function toggleDark() {{
        document.body.classList.toggle("dark-mode");
    }}
    </script>

    </body>
    </html>
    """

# -----------------------------
# SAVE PATIENT
# -----------------------------
@app.route("/add_patient", methods=["POST"])
def add_patient():

    if "user" not in session:
        return redirect("/")

    name = request.form["name"]
    phone = request.form["phone"]
    address = request.form["address"]
    amount = request.form["amount"]

    cursor = db.cursor()

    # VALIDATION
    if not name or not phone or not address:
        return "❌ Missing data"

    cursor.execute("SELECT id FROM patients WHERE phone=%s", (phone,))
    exist = cursor.fetchone()

    if exist:
        return "❌ This phone already exists"

    # INSERT PATIENT
    cursor.execute(
        "INSERT INTO patients (name, phone, address) VALUES (%s, %s, %s)",
        (name, phone, address)
    )
    db.commit()

    patient_id = cursor.lastrowid

    cursor.execute(
        "INSERT INTO visits (patient_id, service_id, amount_paid, date) VALUES (%s, 1, %s, CURDATE())",
        (patient_id, amount)
    )
    db.commit()

    return redirect("/dashboard")

# -----------------------------
# PATIENT PROFILE
# -----------------------------
@app.route("/patient/<int:id>")
def patient_profile(id):

    if "user" not in session:
        return redirect("/")

    cursor = db.cursor()

    cursor.execute("SELECT name, phone, address, notes FROM patients WHERE id=%s", (id,))
    patient = cursor.fetchone()

    if not patient:
        return "Patient not found"

    cursor.execute("""
        SELECT services.name, visits.amount_paid, visits.date
        FROM visits
        JOIN services ON visits.service_id = services.id
        WHERE visits.patient_id = %s
    """, (id,))
    visits = cursor.fetchall()

    rows = ""
    total = 0

    for v in visits:
        total += v[1]
        rows += f"""
        <tr>
            <td>{v[0]}</td>
            <td>{v[1]}</td>
            <td>{v[2]}</td>
        </tr>
        """

    # ✅ مهم: ده يتحط هنا قبل return
    notes = patient[3] if patient[3] else ""

    notes_section = f"""
    <div class="mt-4">
        <h5>📝 Notes</h5>

        <form method="POST" action="/update_notes/{id}">
            <textarea name="notes" class="form-control mb-2" rows="4">{notes}</textarea>

            <button class="btn btn-main w-100">
                <i class="fas fa-save"></i> Save Notes
            </button>
        </form>
    </div>
    """

    return f"""
    <html>
    <head>

    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css"/>

    <style>
    body {{
        background: linear-gradient(135deg, #cce6ff, #99ccff);
        font-family: Arial;
    }}

    .box {{
        width: 600px;
        margin: auto;
        margin-top: 40px;
        padding: 25px;
        background: white;
        border-radius: 20px;
        box-shadow: 0px 5px 20px rgba(0,0,0,0.2);
    }}

    h2 {{
        color: #0066cc;
        text-align: center;
    }}

    th {{
        background: #3399ff;
        color: white;
    }}

    .btn-main {{
        background: #0066cc;
        color: white;
        border: none;
    }}

    .btn-main:hover {{
        background: #004080;
    }}
    </style>

    </head>

    <body>

    <div class="box animate__animated animate__fadeInUp">

        <h2>👤 Patient Profile</h2>

        <p><b>Name:</b> {patient[0]}</p>
        <p><b>Phone:</b> {patient[1]}</p>
        <p><b>Address:</b> {patient[2]}</p>

        {notes_section}

        <h4 class="text-center mt-3">💰 Total Paid: {total} EGP</h4>

        <table class="table text-center">
            <tr>
                <th>Service</th>
                <th>Paid</th>
                <th>Date</th>
            </tr>
            {rows}
        </table>

        <a href="/edit_patient/{id}" class="btn btn-warning mt-3">Edit Patient</a>

        <form method="POST" action="/add_payment/{id}" class="mt-3">
            <input type="number" name="amount" class="form-control mb-2" placeholder="💰 Add Payment" required>
            <button class="btn btn-main w-100">
                Add Payment
            </button>
        </form>

        <div class="text-center mt-3">
            <a href="/dashboard" class="btn btn-secondary">⬅ Back</a>
        </div>

    </div>

    </body>
    </html>
    """


# -----------------------------
# ADD PAYMENT
# -----------------------------
@app.route("/add_payment/<int:id>", methods=["POST"])
def add_payment(id):

    if "user" not in session:
        return redirect("/")

    amount = request.form["amount"]

    cursor = db.cursor()
    cursor.execute("""
        INSERT INTO visits (patient_id, service_id, amount_paid, date)
        VALUES (%s, 1, %s, CURDATE())
    """, (id, amount))
    db.commit()

    return redirect(f"/patient/{id}")

# -----------------------------
# RUN
# -----------------------------
@app.route("/edit_patient/<int:id>", methods=["GET"])
def edit_patient(id):

    if "user" not in session:
        return redirect("/")

    cursor = db.cursor()
    cursor.execute("SELECT name, phone, address FROM patients WHERE id=%s", (id,))
    patient = cursor.fetchone()

    return f"""
    <html>
    <body style="background:#f8c8dc; font-family:Arial; text-align:center;">

    <div style="width:400px;margin:auto;margin-top:50px;background:white;padding:20px;border-radius:15px;">

    <h2>Edit Patient ✏️</h2>

    <form method="POST" action="/update_patient/{id}">

        <input type="text" name="name" value="{patient[0]}" placeholder="Name" required><br><br>

        <input type="text" name="phone" value="{patient[1]}" placeholder="Phone" required><br><br>

        <input type="text" name="address" value="{patient[2]}" placeholder="Address" required><br><br>

        <button type="submit">Update</button>

    </form>

    <br>
    <a href="/patient/{id}">⬅ Back</a>

    </div>

    </body>
    </html>
    """
@app.route("/update_patient/<int:id>", methods=["POST"])
def update_patient(id):

    if "user" not in session:
        return redirect("/")

    name = request.form["name"]
    phone = request.form["phone"]
    address = request.form["address"]

    cursor = db.cursor()

    cursor.execute("""
        UPDATE patients
        SET name=%s, phone=%s, address=%s
        WHERE id=%s
    """, (name, phone, address, id))

    db.commit()

    return redirect(f"/patient/{id}")

@app.route("/update_notes/<int:id>", methods=["POST"])
def update_notes(id):

    if "user" not in session:
        return redirect("/")

    notes = request.form["notes"]

    cursor = db.cursor()
    cursor.execute(
        "UPDATE patients SET notes=%s WHERE id=%s",
        (notes, id)
    )
    db.commit()

    return redirect(f"/patient/{id}")

@app.route("/daily_report")
def daily_report():

    if "user" not in session:
        return redirect("/")

    cursor = db.cursor()

    # عدد العملاء النهاردة
    cursor.execute("""
        SELECT COUNT(DISTINCT patient_id)
        FROM visits
        WHERE DATE(date) = CURDATE()
    """)
    total_patients = cursor.fetchone()[0]

    # إجمالي الفلوس النهاردة
    cursor.execute("""
        SELECT IFNULL(SUM(amount_paid), 0)
        FROM visits
        WHERE DATE(date) = CURDATE()
    """)
    total_money = cursor.fetchone()[0]

    return f"""
    <html>
    <head>

    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">

    <style>
    body {{
        background: linear-gradient(135deg, #ffc0cb, #e6b3ff);
        font-family: Arial;
    }}

    .box {{
        width: 400px;
        margin: auto;
        margin-top: 100px;
        padding: 30px;
        background: #ffe6f0;
        border-radius: 20px;
        box-shadow: 0px 5px 20px rgba(0,0,0,0.2);
        text-align: center;
    }}

    h2 {{
        color: #6a0dad;
    }}

    .num {{
        font-size: 30px;
        font-weight: bold;
        color: #ff3399;
    }}

    .btn-main {{
        background: #ff66b2;
        color: white;
        border: none;
    }}
    </style>

    </head>

    <body>

    <div class="box">

        <h2>📊 Daily Report</h2>

        <p>👤 Patients Today</p>
        <div class="num">{total_patients}</div>

        <p class="mt-3">💰 Income Today</p>
        <div class="num">{total_money} EGP</div>

        <br>

        <a href="/dashboard" class="btn btn-main">⬅ Back</a>

    </div>

    </body>
    </html>
    """
@app.route("/delete_patient/<int:id>")
def delete_patient(id):

    if "user" not in session:
        return redirect("/")

    cursor = db.cursor()

    # امسح الزيارات الأول
    cursor.execute("DELETE FROM visits WHERE patient_id=%s", (id,))

    # امسح المريض
    cursor.execute("DELETE FROM patients WHERE id=%s", (id,))

    db.commit()

    return redirect("/dashboard")


@app.route("/attendance", methods=["GET"])
def attendance_page():

    if "user" not in session:
        return redirect("/")

    return """
    <html>
    <head>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
    body {
        background: linear-gradient(135deg, #ffc0cb, #e6b3ff);
        font-family: Arial;
        text-align:center;
    }
    .box {
        width:400px;
        margin:auto;
        margin-top:80px;
        padding:30px;
        background:#ffe6f0;
        border-radius:20px;
    }
    .btn-main {
        background:#ff66b2;
        color:white;
        border:none;
    }
    </style>
    </head>

    <body>

    <div class="box">
        <h2>👩‍⚕️ Doctor Attendance</h2>

        <form method="POST" action="/check_in">
            <input type="text" name="doctor_name" class="form-control mb-2" placeholder="Doctor Name" required>
            <button class="btn btn-success w-100 mb-2">✅ Check In</button>
        </form>

        <form method="POST" action="/check_out">
            <input type="text" name="doctor_name" class="form-control mb-2" placeholder="Doctor Name" required>
            <button class="btn btn-danger w-100">⏰ Check Out</button>
        </form>

        <br>
        <a href="/dashboard" class="btn btn-secondary">⬅ Back</a>
    </div>

    </body>
    </html>
    """



@app.route("/check_in", methods=["POST"])
def check_in():

    if "user" not in session:
        return redirect("/")

    doctor = request.form["doctor_name"]

    cursor = db.cursor()

    # نتأكد مش داخل قبل كده
    cursor.execute("""
        SELECT * FROM doctor_attendance
        WHERE doctor_name=%s AND check_out IS NULL
    """, (doctor,))
    
    exist = cursor.fetchone()

    if exist:
        return "❌ Doctor already checked in"

    cursor.execute("""
        INSERT INTO doctor_attendance (doctor_name, check_in)
        VALUES (%s, NOW())
    """, (doctor,))

    db.commit()

    return redirect("/attendance")


@app.route("/check_out", methods=["POST"])
def check_out():

    if "user" not in session:
        return redirect("/")

    doctor = request.form["doctor_name"]

    cursor = db.cursor()

    cursor.execute("""
        UPDATE doctor_attendance
        SET check_out = NOW()
        WHERE doctor_name=%s AND check_out IS NULL
    """, (doctor,))

    db.commit()

    return redirect("/attendance")




@app.route("/doctor_report")
def doctor_report():

    if "user" not in session:
        return redirect("/")

    cursor = db.cursor()

    cursor.execute("""
        SELECT 
            doctor_name,
            COUNT(*) AS shifts,
            SEC_TO_TIME(SUM(TIMESTAMPDIFF(SECOND, check_in, check_out))) AS total_hours,
            SUM(TIMESTAMPDIFF(HOUR, check_in, check_out)) AS hours_number
        FROM doctor_attendance
        WHERE check_out IS NOT NULL
        GROUP BY doctor_name
        ORDER BY hours_number DESC
    """)

    data = cursor.fetchall()

    rows = ""
    labels = []
    hours = []

    for d in data:
        rows += f"""
        <tr>
            <td>👩‍⚕️ {d[0]}</td>
            <td>{d[1]}</td>
            <td>{d[2]}</td>
        </tr>
        """

        labels.append(d[0])
        hours.append(d[3] if d[3] else 0)

    return f"""
    <html>
    <head>

    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">

    <!-- Chart.js -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

    <!-- Animate -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css"/>

    <style>

    body {{
        background: linear-gradient(135deg, #ffc0cb, #e6b3ff);
        font-family: Arial;
    }}

    .box {{
        width: 800px;
        margin: auto;
        margin-top: 40px;
        padding: 25px;
        background: #ffe6f0;
        border-radius: 20px;
        box-shadow: 0px 5px 25px rgba(0,0,0,0.2);
    }}

    h2 {{
        color: #6a0dad;
        text-align: center;
        font-weight: bold;
    }}

    table {{
        margin-top: 20px;
        background: white;
        border-radius: 10px;
        overflow: hidden;
    }}

    th {{
        background: #cc66ff;
        color: white;
    }}

    .chart-box {{
        margin-top: 30px;
    }}

    </style>

    </head>

    <body>

    <div class="box animate__animated animate__fadeInUp">

        <h2>👩‍⚕️ Doctors Performance Report</h2>

        <table class="table text-center">
            <tr>
                <th>Doctor</th>
                <th>Shifts</th>
                <th>Total Hours</th>
            </tr>

            {rows}

        </table>

        <div class="chart-box">
            <canvas id="chart"></canvas>
        </div>

        <div class="text-center mt-4">
            <a href="/dashboard" class="btn btn-secondary">⬅ Back</a>
        </div>

    </div>

    <script>

    const ctx = document.getElementById('chart');

    new Chart(ctx, {{
        type: 'bar',
        data: {{
            labels: {labels},
            datasets: [{{
                label: 'Working Hours',
                data: {hours},
                borderWidth: 1
            }}]
        }},
        options: {{
            scales: {{
                y: {{
                    beginAtZero: true
                }}
            }}
        }}
    }});

    </script>

    </body>
    </html>
    """
    


@app.route("/add_appointment", methods=["GET"])
def add_appointment_form():

    return """
    <html>
    <head>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">

    <style>
    body {
        background: linear-gradient(135deg, #ffc0cb, #e6b3ff);
        font-family: Arial;
    }

    .box {
        width: 400px;
        margin: auto;
        margin-top: 80px;
        padding: 25px;
        background: #ffe6f0;
        border-radius: 20px;
    }
    </style>

    </head>

    <body>

    <div class="box">
        <h3 class="text-center">📅 Book Appointment</h3>

        <form method="POST" action="/add_appointment">

            <input type="text" name="patient_name" class="form-control mb-2" placeholder="👤 Name" required>

            <input type="text" name="phone" class="form-control mb-2" placeholder="📞 Phone" required>

            <input type="text" name="doctor_name" class="form-control mb-2" placeholder="👩‍⚕️ Doctor" required>

            <input type="date" name="date" class="form-control mb-2" required>

            <input type="time" name="time" class="form-control mb-3" required>

            <button class="btn btn-main w-100">Save</button>

        </form>
    </div>

    </body>
    </html>
    """

@app.route("/add_appointment", methods=["POST"])
def add_appointment():

    patient_name = request.form["patient_name"]
    phone = request.form["phone"]
    doctor_name = request.form["doctor_name"]
    date = request.form["date"]
    time = request.form["time"]

    cursor = db.cursor()

    cursor.execute("""
        INSERT INTO appointments 
        (patient_name, phone, doctor_name, appointment_date, appointment_time)
        VALUES (%s, %s, %s, %s, %s)
    """, (patient_name, phone, doctor_name, date, time))

    db.commit()

    return redirect("/appointments")




@app.route("/appointments")
def appointments():

    search_date = request.args.get("date")

    cursor = db.cursor()

    if search_date:
        cursor.execute("""
            SELECT * FROM appointments
            WHERE appointment_date = %s
            ORDER BY appointment_time
        """, (search_date,))
    else:
        cursor.execute("""
            SELECT * FROM appointments
            ORDER BY appointment_date, appointment_time
        """)

    data = cursor.fetchall()

    rows = ""

    for d in data:
        rows += f"""
        <tr>
            <td>{d[1]}</td>
            <td>{d[2]}</td>
            <td>{d[3]}</td>
            <td>{d[4]}</td>
            <td>{d[5]}</td>
            <td>{d[6]}</td>
        </tr>
        """

    return f"""
    <html>
    <head>

    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">

    <style>
    body {{
        background: linear-gradient(135deg, #ffc0cb, #e6b3ff);
    }}

    table {{
        background: white;
    }}

    th {{
        background: #cc66ff;
        color: white;
    }}
    </style>

    </head>

    <body>

    <div class="container mt-4">

        <h2 class="text-center">📅 Appointments</h2>

        <div class="text-center mb-3">
            <a href="/add_appointment" class="btn btn-main">➕ New Booking</a>
        </div>

        <div class="text-center mt-3">
            <a href="/dashboard" class="btn btn-secondary">⬅ Back</a>
        </div>
        <form method="GET" class="text-center mb-3">
            <input type="date" name="date" class="form-control mb-2">
            <button class="btn btn-main">🔍 Filter</button>
        </form>

        <table class="table text-center">
            <tr>
                <th>Name</th>
                <th>Phone</th>
                <th>Doctor</th>
                <th>Date</th>
                <th>Time</th>
                <th>Status</th>
            </tr>

            {rows}

        </table>

    </div>

    </body>
    </html>
    """

@app.route("/monthly_report")
def monthly_report():

    if "user" not in session:
        return redirect("/")

    cursor = db.cursor()

    # عدد المرضى في الشهر
    cursor.execute("""
        SELECT COUNT(DISTINCT patient_id)
        FROM visits
        WHERE MONTH(date) = MONTH(CURDATE())
        AND YEAR(date) = YEAR(CURDATE())
    """)
    total_patients = cursor.fetchone()[0]

    # الفلوس في الشهر
    cursor.execute("""
        SELECT IFNULL(SUM(amount_paid), 0)
        FROM visits
        WHERE MONTH(date) = MONTH(CURDATE())
        AND YEAR(date) = YEAR(CURDATE())
    """)
    total_money = cursor.fetchone()[0]

    return f"""
    <html>
    <head>

    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">

    <style>
    body {{
        background: linear-gradient(135deg, #ffc0cb, #e6b3ff);
        font-family: Arial;
    }}

    .box {{
        width: 400px;
        margin: auto;
        margin-top: 100px;
        padding: 30px;
        background: #ffe6f0;
        border-radius: 20px;
        text-align: center;
        box-shadow: 0px 5px 20px rgba(0,0,0,0.2);
    }}

    .num {{
        font-size: 30px;
        font-weight: bold;
        color: #ff3399;
    }}

    .btn-main {{
        background: #ff66b2;
        color: white;
    }}
    </style>

    </head>

    <body>

    <div class="box">

        <h2>📊 Monthly Report</h2>

        <p>👤 Patients This Month</p>
        <div class="num">{total_patients}</div>

        <p class="mt-3">💰 Income This Month</p>
        <div class="num">{total_money} EGP</div>

        <br>

        <a href="/dashboard" class="btn btn-main">⬅ Back</a>

    </div>

    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(debug=True)