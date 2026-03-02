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

    print("Received message:", message)

    # Extract video_id from message
    video_id = message["video_id"]

    # =========================
    # FETCH VIDEO FROM MONGODB
    # =========================

    video_file = fs.get(ObjectId(video_id))

    video_data = video_file.read()

    print("Video fetched from MongoDB")


    # =========================
    # SIMULATE VIDEO → MP3 CONVERSION
    # (REAL conversion added later)
    # =========================

    mp3_data = video_data   # testing phase


    # =========================
    # STORE MP3 INTO MONGODB
    # =========================

    mp3_id = fs.put(
        mp3_data,
        filename="converted.mp3"
    )

    print("MP3 stored in MongoDB:", mp3_id)


    # =========================
    # SEND MESSAGE TO NOTIFICATION QUEUE
    # =========================

    send_message(
        queue_name="mp3_ready",
        message={
            "mp3_id": str(mp3_id)
        }
    )

    print("Sent conversion_done message")


# =========================
# START CONSUMING MESSAGES
# =========================

print("Converter Service started. Waiting for messages...")

consume_message(
    queue_name="video_upload",
    callback=process_video
)