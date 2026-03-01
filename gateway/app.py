# =========================
# IMPORT LIBRARIES
# =========================
# Flask → create web server
from flask import Flask, request, jsonify, render_template, redirect, url_for

# requests → allows gateway to talk to auth-service
import requests


# =========================
# CREATE FLASK APP
# =========================
app = Flask(__name__)


# =========================
# AUTH SERVICE INTERNAL URL
# Docker service name = auth-service
# Port inside container = 5000
# =========================
AUTH_SERVICE_URL = "http://auth-service:5000"


# =========================
# HOME PAGE
# =========================
@app.route("/")
def home():

    return """
    <h2>API Gateway</h2>
    <a href="/register">Register</a><br>
    <a href="/login">Login</a>
    """


# =========================
# REGISTER PAGE (HTML)
# =========================
@app.route("/register", methods=["GET"])
def register_page():

    return """
    <h2>Register</h2>
    <form method="POST">
        Username: <input name="username"><br>
        Email: <input name="email"><br>
        Password: <input name="password" type="password"><br>
        <button type="submit">Register</button>
    </form>
    """


# =========================
# REGISTER FORM SUBMIT
# Gateway forwards to auth-service
# =========================
@app.route("/register", methods=["POST"])
def register():

    username = request.form.get("username")
    email = request.form.get("email")
    password = request.form.get("password")

    # Send request to auth-service
    response = requests.post(
        f"{AUTH_SERVICE_URL}/register",
        json={
            "username": username,
            "email": email,
            "password": password
        }
    )

    return response.text, response.status_code


# =========================
# LOGIN PAGE
# =========================
@app.route("/login", methods=["GET"])
def login_page():

    return """
    <h2>Login</h2>
    <form method="POST">
        Username: <input name="username"><br>
        Password: <input name="password" type="password"><br>
        <button type="submit">Login</button>
    </form>
    """


# =========================
# LOGIN SUBMIT
# Gateway forwards to auth-service
# =========================
@app.route("/login", methods=["POST"])
def login():

    username = request.form.get("username")
    password = request.form.get("password")

    response = requests.post(
        f"{AUTH_SERVICE_URL}/login",
        json={
            "username": username,
            "password": password
        }
    )

    return response.text, response.status_code


# =========================
# RUN APP
# =========================
if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )