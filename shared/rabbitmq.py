# =========================
# IMPORT LIBRARIES
# =========================

import pika
import json


# =========================
# RABBITMQ CONNECTION SETTINGS
# =========================

RABBITMQ_HOST = "rabbitmq"


# =========================
# SEND MESSAGE FUNCTION
# Used by Gateway and Converter
# =========================
def send_message(queue_name, message):

    # Create connection
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST)
    )

    # Create channel
    channel = connection.channel()

    # Declare queue
    channel.queue_declare(queue=queue_name)

    # Publish message
    channel.basic_publish(
        exchange="",
        routing_key=queue_name,
        body=json.dumps(message)
    )

    print(f"Message sent to queue '{queue_name}'")

    # Close connection
    connection.close()


# =========================
# CONSUME MESSAGE FUNCTION
# Used by Converter and Notification service
# =========================
def consume_message(queue_name, callback):

    # Create connection
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST)
    )

    # Create channel
    channel = connection.channel()

    # Declare queue
    channel.queue_declare(queue=queue_name)

    print(f"Waiting for messages in queue '{queue_name}'...")


    # Wrapper to convert JSON → dict
    def wrapper(ch, method, properties, body):

        message = json.loads(body)

        callback(message)


    # Start consuming
    channel.basic_consume(
        queue=queue_name,
        on_message_callback=wrapper,
        auto_ack=True
    )

    channel.start_consuming()