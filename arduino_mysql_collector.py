import json
import queue
import threading
import time

import mysql.connector
import paho.mqtt.client as mqtt


# MQTT broker configuration
MQTT_HOST = "192.168.232.253"
MQTT_PORT = 1883
MQTT_TOPIC = "#"

# MySQL configuration
MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3307,
    "user": "pythonuser",
    "password": "12",
    "database": "python_class"
}

# Database writing configuration
BATCH_SIZE = 100
FLUSH_INTERVAL = 1
message_queue = queue.Queue(maxsize=10000)
stop_event = threading.Event()


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker.")
        client.subscribe(MQTT_TOPIC, qos=1)
        print("Subscribed to:", MQTT_TOPIC)
    else:
        print("MQTT connection failed:", reason_code)


def on_message(client, userdata, message):
    try:
        payload = json.loads(message.payload.decode("utf-8"))

        if not isinstance(payload, dict):
            print("Skipped non-object JSON:", message.topic)
            return

        item = (message.topic, json.dumps(payload))

        try:
            message_queue.put_nowait(item)
        except queue.Full:
            print("WARNING: Queue full. Message dropped.")

    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        print("Invalid JSON message:", error)


def database_worker():
    connection = None
    batch = []
    last_flush = time.monotonic()

    sql = """
        INSERT INTO sensor_readings (topic, sensor_data)
        VALUES (%s, %s)
    """

    while not stop_event.is_set() or not message_queue.empty() or batch:
        try:
            if connection is None or not connection.is_connected():
                connection = mysql.connector.connect(**MYSQL_CONFIG)
                print("Connected to MySQL.")

            while len(batch) < BATCH_SIZE:
                try:
                    item = message_queue.get(timeout=0.1)
                    batch.append(item)
                except queue.Empty:
                    break

            elapsed = time.monotonic() - last_flush

            if batch and (
                len(batch) >= BATCH_SIZE
                or elapsed >= FLUSH_INTERVAL
                or stop_event.is_set()
            ):
                cursor = connection.cursor()

                try:
                    cursor.executemany(sql, batch)
                    connection.commit()
                finally:
                    cursor.close()

                print("Saved", len(batch), "sensor messages.")
                for item in batch:
                    message_queue.task_done()

                batch.clear()
                last_flush = time.monotonic()

        except mysql.connector.Error as error:
            print("MySQL error:", error)

            if connection is not None:
                try:
                    connection.rollback()
                    connection.close()
                except mysql.connector.Error:
                    pass

            connection = None
            time.sleep(2)

    if connection is not None and connection.is_connected():
        connection.close()


def main():
    worker = threading.Thread(target=database_worker)
    worker.start()

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="arduino-mysql-collector",
        protocol=mqtt.MQTTv311
    )

    client.on_connect = on_connect
    client.on_message = on_message
    client.reconnect_delay_set(min_delay=1, max_delay=30)

    try:
        client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
        client.loop_start()

        print("Arduino MQTT-to-MySQL collector started.")
        print("Press Ctrl+C to stop.")

        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping collector...")

    finally:
        client.disconnect()
        client.loop_stop()
        stop_event.set()
        worker.join()
        print("Collector stopped.")


if __name__ == "__main__":
    main()