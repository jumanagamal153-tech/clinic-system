import mysql.connector
import bcrypt

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="clinic_system"
)

cursor = db.cursor()

username = "xoxo"
password = "600600"

hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

cursor.execute(
    "INSERT INTO users (username, password) VALUES (%s, %s)",
    (username, hashed)
)

db.commit()

print("User created successfully ✅")