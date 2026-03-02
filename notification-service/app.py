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
# HANDLE MESSAGE FROM QUEUE
# =========================

def handle_notification(message):

    # =========================
    # EXTRACT MP3 ID
    # =========================

    mp3_id = message["mp3_id"]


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