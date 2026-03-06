# =========================
# NOTIFICATION SERVICE
# =========================
# Purpose:
# Receives message from RabbitMQ when MP3 conversion is complete
#
# CURRENT ITERATION MESSAGE FORMAT:
# {
#     "mp3_id": "some_id"
# }
#
# Future iteration will include:
# video_id, username, filename, etc.
# =========================

# =========================
# EMAIL SENDING LIBRARIES
# =========================

# SMTP library used to send email
import smtplib

# Used to format email content
from email.mime.text import MIMEText

# MySQL connector to retrieve user's email
import mysql.connector

# =========================
# IMPORT RABBITMQ CONSUMER
# =========================
from shared.rabbitmq import consume_message

# =========================
# IMPORT LIBRARIES
# =========================
# MongoDB client
from pymongo import MongoClient
# =========================
# CONNECT TO MONGODB
# =========================
client = MongoClient("mongodb://mongodb:27017")
db = client["video_db"]
status_collection = db["conversion_status"]

# =========================
# GET USER EMAIL FROM AUTH DATABASE
# This function queries the MySQL users table
# to retrieve the email address for a given user_id
# =========================

def get_user_email(user_id):

    # Connect to MySQL (same DB used by auth-service)
    conn = mysql.connector.connect(
        host="mysql",
        user="authuser",
        password="authpassword",
        database="authdb"
    )

    cursor = conn.cursor()

    # Query the email from users table
    cursor.execute(
        "SELECT email FROM users WHERE id=%s",
        (user_id,)
    )

    result = cursor.fetchone()

    # Close DB connection
    cursor.close()
    conn.close()

    # If email exists return it
    if result:
        return result[0]

    # If user not found return None
    return None
    
# =========================
# SEND EMAIL NOTIFICATION
# Sends email when MP3 conversion is complete
# =========================

def send_email(to_email, mp3_id):

    # Create download link for user
    download_link = f"http://localhost:5000/download/{mp3_id}"

    # Email body message
    body = f"""
        Your MP3 conversion is complete!

        Download your file here:
        {download_link}
        """

    # Create email object
    msg = MIMEText(body)

    msg["Subject"] = "Your MP3 is Ready"
    msg["From"] = "noreply@converter.com"
    msg["To"] = to_email

    # Connect to MailHog SMTP server
    server = smtplib.SMTP("mailhog", 1025)

    # Send email
    server.sendmail(
        msg["From"],
        [to_email],
        msg.as_string()
    )

    # Close SMTP connection
    server.quit()

    print("Email notification sent to:", to_email)
# =========================
# HANDLE MESSAGE FROM QUEUE
# =========================

def handle_notification(message):

    # =========================
    # EXTRACT MP3 ID
    # =========================

    # =========================
    # EXTRACT DATA FROM MESSAGE
    # =========================

    mp3_id = message["mp3_id"]
    user_id = message["user_id"]


    # =========================
    # RETRIEVE USER EMAIL
    # =========================

    email = get_user_email(user_id)


    # =========================
    # SEND EMAIL NOTIFICATION
    # =========================

    if email:
        send_email(email, mp3_id)

    # =========================
    # STORE CONVERSION STATUS
    # =========================

    status_collection.insert_one({
        "mp3_id": mp3_id,
        "user_id": message["user_id"],
        "status": "completed"
    })

    print("[Notification-service] Conversion status saved to MongoDB")

    # =========================
    # PRINT NOTIFICATION (TESTING PHASE)
    # =========================

    print("\n=================================")
    print("[Notification-service] MP3 READY")
    print("=================================")

    print(f"[Notification-service] MP3 ID: {mp3_id}")
    print("[Notification-service] Conversion completed successfully")

    print("=================================\n")


# =========================
# START SERVICE
# =========================

print("=================================")
print("Notification Service Started")
print("Waiting for mp3_ready messages...")
print("=================================")


# =========================
# CONSUME FROM mp3_ready QUEUE
# =========================

consume_message(
    queue_name="mp3_ready",
    callback=handle_notification
)