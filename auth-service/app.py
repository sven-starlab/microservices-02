# ============================================================
# AUTH SERVICE
# ============================================================
# Handles:
# - User Registration (username, email, password)
# - User Login (username, password)
# - JWT Token Generation
# ============================================================

from flask import Flask, request, jsonify
import mysql.connector
import jwt
import datetime

# ============================================================
# CREATE FLASK APP
# ============================================================

app = Flask(__name__)

# ============================================================
# SECRET KEY FOR JWT
# ============================================================

SECRET_KEY = "mysecretkey"


# ============================================================
# DATABASE CONNECTION FUNCTION
# ============================================================

def get_db_connection():

    return mysql.connector.connect(
        host="mysql",
        user="authuser",
        password="authpassword",
        database="authdb"
    )


# ============================================================
# CREATE USERS TABLE
# ============================================================

def create_users_table():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(255) UNIQUE,
            email VARCHAR(255) UNIQUE,
            password VARCHAR(255)
        )
    """)

    conn.commit()

    cursor.close()
    conn.close()


create_users_table()


# ============================================================
# REGISTER ROUTE
# ============================================================

@app.route("/register", methods=["POST"])
def register():

    data = request.json

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    # Validate input
    if not username or not email or not password:

        return jsonify({
            "message": "Username, email, and password required"
        }), 400


    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        cursor.execute(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
            (username, email, password)
        )

        conn.commit()

        return jsonify({
            "message": "User registered successfully"
        }), 201


    except mysql.connector.IntegrityError:

        return jsonify({
            "message": "Username or email already exists"
        }), 400


    finally:

        cursor.close()
        conn.close()


# ============================================================
# LOGIN ROUTE
# ============================================================

@app.route("/login", methods=["POST"])
def login():

    data = request.json

    username = data.get("username")
    password = data.get("password")

    if not username or not password:

        return jsonify({
            "message": "Username and password required"
        }), 400


    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, email FROM users WHERE username=%s AND password=%s",
        (username, password)
    )

    user = cursor.fetchone()

    cursor.close()
    conn.close()


    if user:

        token = jwt.encode(
            {
                "user_id": user[0],
                "username": username,
                "user_email": user[1],
                "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=240)
            },
            SECRET_KEY,
            algorithm="HS256"
        )

        return jsonify({
            "token": token,
            "user_id": str(user[0])
        })


    else:

        return jsonify({
            "message": "Invalid username or password"
        }), 401


# ============================================================
# RUN SERVICE
# ============================================================

if __name__ == "__main__":

    app.run(host="0.0.0.0", port=5000)