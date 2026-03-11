# =========================
# IMPORT LIBRARIES
# =========================

# MongoDB client
from pymongo import MongoClient

# GridFS for storing files
import gridfs

# RabbitMQ messaging module
from shared.rabbitmq import consume_message, send_message

# =========================
# REQUIRED FOR MONGODB ID CONVERSION
# =========================

from bson import ObjectId

# =========================
# CONNECT TO MONGODB
# =========================

# Connect to MongoDB container
client = MongoClient("mongodb://mongodb:27017")

# Select database
db = client["video_db"]

# Create GridFS instance
fs = gridfs.GridFS(db)


# =========================
# CONVERSION FUNCTION
# This runs when message received from RabbitMQ
# =========================
def process_video(message):

    print("[Converter-service] Received video upload message:", message)

    # Extract video_id from message
    video_id = message["video_id"]

    # =========================
    # FETCH VIDEO FROM MONGODB
    # =========================

    video_file = fs.get(ObjectId(video_id))

    video_data = video_file.read()

    print("[Converter-service] Video fetched from MongoDB")


    # =========================
    # REAL VIDEO → MP3 CONVERSION USING FFmpeg
    # =========================

    import subprocess
    import os

    # Temporary file paths inside container
    video_path = "/tmp/input_video"
    mp3_path = "/tmp/output_audio.mp3"

    # =========================
    # SAVE VIDEO TEMPORARILY
    # =========================
    with open(video_path, "wb") as f:
        f.write(video_data)

    print("[Converter-service] Video saved temporarily")

    # =========================
    # CONVERT VIDEO → MP3
    # =========================
    subprocess.run([
        "ffmpeg",
        "-i", video_path,
        "-q:a", "0",
        "-map", "a",
        mp3_path
    ], check=True)

    print("[Converter-service] Video converted to MP3")

    # =========================
    # READ CONVERTED MP3
    # =========================
    with open(mp3_path, "rb") as f:
        mp3_data = f.read()

    # =========================
    # CLEANUP TEMP FILES
    # =========================
    os.remove(video_path)
    os.remove(mp3_path)


    # =========================
    # STORE MP3 INTO MONGODB
    # =========================

    mp3_id = fs.put(
        mp3_data,
        filename="converted.mp3"
    )

    print("[Converter-service] MP3 stored in MongoDB:", mp3_id)


    # =========================
    # SEND MESSAGE TO NOTIFICATION QUEUE
    # =========================

    send_message(
        queue_name="mp3_ready",
        message={
            "mp3_id": str(mp3_id),
            "user_id": message["user_id"],
            "user_email": message["user_email"]
        }
    )

    print("[Converter-service] Sent mp3_ready message")


# =========================
# START CONSUMING MESSAGES
# =========================

print("Converter Service started. Waiting for messages...")

consume_message(
    queue_name="video_upload",
    callback=process_video
)