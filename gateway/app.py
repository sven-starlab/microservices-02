# =========================
# IMPORT LIBRARIES
# =========================
# =========================
# Import RabbitMQ helper
# =========================
from shared.rabbitmq import send_message
# Flask → create web server
from flask import Flask, request, jsonify, render_template, redirect, url_for

# requests → allows gateway to talk to auth-service
import requests

# =========================
# MongoDB library
# =========================
from pymongo import MongoClient

# =========================
# File handling
# =========================
import gridfs

# =========================
# Needed for downloading files
# =========================
from flask import send_file
from bson import ObjectId
import io

# =========================
# CREATE FLASK APP
# =========================
app = Flask(__name__)

# =========================
# CONNECT TO MONGODB
# =========================

# Connect to MongoDB container
mongo_client = MongoClient("mongodb://mongodb:27017")

# Create database
db = mongo_client["video_db"]

# GridFS allows storing large files (video, mp3)
fs = gridfs.GridFS(db)

# =========================
# JWT AUTHENTICATION
# =========================
import jwt
from functools import wraps

SECRET_KEY = "mysecretkey"

# =========================
# AUTH SERVICE INTERNAL URL
# Docker service name = auth-service
# Port inside container = 5000
# =========================
AUTH_SERVICE_URL = "http://auth-service:5000"

# =========================
# TOKEN VERIFICATION DECORATOR
# =========================
def token_required(f):

    @wraps(f)
    def decorated(*args, **kwargs):

        token = request.headers.get("Authorization")

        if not token:
            return jsonify({"message": "Token is missing"}), 401

        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            request.user = data
        except jwt.ExpiredSignatureError:
            return jsonify({"message": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"message": "Invalid token"}), 401

        return f(*args, **kwargs)

    return decorated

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
# REGISTER PAGE
# Load register.html template
# =========================
@app.route("/register", methods=["GET"])
def register_page():

    return render_template("register.html")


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
# Load login.html template
# =========================
@app.route("/login", methods=["GET"])
def login_page():

    return render_template("login.html")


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
# UPLOAD PAGE
# Show upload form
# =========================
@app.route("/upload", methods=["GET"])
def upload_page():

    return render_template("upload.html")


# =========================
# HANDLE VIDEO UPLOAD
# Store video inside MongoDB
# =========================
@app.route("/upload", methods=["POST"])
@token_required
def upload_video():

    # Get uploaded file
    video = request.files["video"]

    # Store file inside MongoDB GridFS
    file_id = fs.put(
        video,
        filename=video.filename
    )
    # =========================
    # SEND MESSAGE TO RABBITMQ
    # Notify converter service
    # =========================
    message = {
        "video_id": str(file_id),
        "filename": video.filename,
        "user_id": request.user["user_id"]
    }

    send_message("video_upload", message)

    return jsonify({
        "message": "Video uploaded successfully",
        "video_id": str(file_id)
    })
    
# =========================
# DOWNLOAD MP3 ENDPOINT
# Fetch MP3 from MongoDB and return to user
# =========================
@app.route("/download/<mp3_id>", methods=["GET"])
@token_required
def download_mp3(mp3_id):

    try:
        # Convert string ID into MongoDB ObjectId
        file = fs.get(ObjectId(mp3_id))
        
        status = db["conversion_status"].find_one({"mp3_id": mp3_id})

        if not status:
            return jsonify({"message": "File not found"}), 404

        if status["user_id"] != request.user["user_id"]:
            return jsonify({"message": "Forbidden"}), 403

        # Read file data into memory
        file_data = file.read()

        print("MP3 downloaded:", mp3_id)

        # Return file to browser
        return send_file(
            io.BytesIO(file_data),
            download_name="converted.mp3",
            as_attachment=True
        )

    except Exception as e:

        print("Download error:", str(e))

        return "File not found", 404
        
# =========================
# CHECK CONVERSION STATUS
# Returns processing or completed
# =========================
@app.route("/status/<mp3_id>", methods=["GET"])
@token_required
def check_status(mp3_id):

    status = db["conversion_status"].find_one({"mp3_id": mp3_id})

    if not status:
        return jsonify({"message": "File not found"}), 404

    # Ownership check
    if status["user_id"] != request.user["user_id"]:
        return jsonify({"message": "Forbidden"}), 403

    return jsonify({
        "mp3_id": mp3_id,
        "status": status["status"]
    })
    
# =========================
# LIST USER FILES
# Shows all MP3 conversions belonging to user
# =========================
@app.route("/myfiles", methods=["GET"])
@token_required
def list_my_files():

    files = db["conversion_status"].find({
        "user_id": request.user["user_id"]
    })

    results = []

    for file in files:
        results.append({
            "mp3_id": file["mp3_id"],
            "status": file["status"]
        })
    
    download_link = None

    if file["status"] == "completed":
        download_link = f"/download/{file['mp3_id']}"

    results.append({
        "mp3_id": file["mp3_id"],
        "status": file["status"],
        "download_url": download_link
    })

    return jsonify(results)

# =========================
# HEALTH CHECK ENDPOINT
# Used to verify service is running
# =========================
@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "service": "gateway",
        "status": "running"
    })

# =========================
# RUN APP
# =========================
if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )