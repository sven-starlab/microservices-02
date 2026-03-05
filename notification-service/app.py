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
# HANDLE MESSAGE FROM QUEUE
# =========================

def handle_notification(message):

    # =========================
    # EXTRACT MP3 ID
    # =========================

    mp3_id = message["mp3_id"]

    # =========================
    # STORE CONVERSION STATUS
    # =========================

    status_collection.insert_one({
        "mp3_id": mp3_id,
        "user_id": message["user_id"],
        "status": "completed"
    })

    print("Conversion status saved to MongoDB")

    # =========================
    # PRINT NOTIFICATION (TESTING PHASE)
    # =========================

    print("\n=================================")
    print("NOTIFICATION RECEIVED")
    print("=================================")

    print(f"MP3 ID: {mp3_id}")
    print("Conversion completed successfully")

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