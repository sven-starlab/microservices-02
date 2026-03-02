# =========================
# RABBITMQ HELPER
# Used to send message to queue
# =========================

import pika
import json


# =========================
# FUNCTION: send_message
# Sends message to RabbitMQ queue
# =========================
def send_message(queue_name, message):

    # =========================
    # Connect to RabbitMQ container
    # hostname MUST match docker-compose service name
    # =========================
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host="rabbitmq")
    )

    # =========================
    # Create channel
    # =========================
    channel = connection.channel()

    # =========================
    # Create queue if not exist
    # =========================
    channel.queue_declare(queue=queue_name)

    # =========================
    # Send message
    # Convert dict → JSON string
    # =========================
    channel.basic_publish(
        exchange="",
        routing_key=queue_name,
        body=json.dumps(message)
    )

    print("Message sent to RabbitMQ:", message)

    # =========================
    # Close connection
    # =========================
    connection.close()