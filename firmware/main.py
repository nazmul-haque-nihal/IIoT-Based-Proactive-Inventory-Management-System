# main.py - Firmware for the IIoT Inventory System on ESP32

import time
import json
import machine
from umqtt.simple import MQTTClient

# --- Configuration ---
# WiFi credentials
WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

# MQTT Broker settings (e.g., public broker for testing, or your own)
# For Firebase, you'd typically use a Google Cloud IoT Core bridge or a similar service.
# For simplicity, we can start with a public MQTT broker like test.mosquitto.org
MQTT_BROKER = "test.mosquitto.org"
MQTT_CLIENT_ID = "esp32-inventory-client-{}".format(machine.unique_id().hex())
MQTT_TOPIC = "iot-inventory/events"

# RFID Reader Configuration (assuming UART connection)
# This is a placeholder. You'll need to replace this with the actual
# library and logic for your specific RFID reader (e.g., MFRC522, UHF reader).
# For example, you might use: from mfrc522 import MFRC522
# And then initialize the reader: reader = MFRC522(sck=18, miso=19, mosi=23, rst=4, cs=5)
# We will simulate the reader for now.
known_tags = {
    "E200341201": "Product A",
    "E200341202": "Product B",
    "E200341203": "Product C"
}
# --- End of Configuration ---


# --- WiFi Connection ---
def connect_wifi():
    """Connects to the configured WiFi network."""
    import network
    sta_if = network.WLAN(network.STA_IF)
    if not sta_if.isconnected():
        print("Connecting to WiFi...")
        sta_if.active(True)
        sta_if.connect(WIFI_SSID, WIFI_PASSWORD)
        while not sta_if.isconnected():
            time.sleep(1)
    print("Network config:", sta_if.ifconfig())

# --- MQTT Functions ---
def connect_mqtt():
    """Connects to the MQTT broker."""
    client = MQTTClient(MQTT_CLIENT_ID, MQTT_BROKER)
    try:
        client.connect()
        print("Connected to MQTT broker at {}".format(MQTT_BROKER))
        return client
    except OSError as e:
        print("Failed to connect to MQTT broker. Retrying...")
        time.sleep(5)
        machine.reset() # Reset on failure

# --- RFID Reader Simulation ---
def read_rfid_tags():
    """
    Simulates reading RFID tags.
    In a real application, this function would interface with your RFID reader hardware.
    It should return a list of tag IDs detected.
    """
    # Replace this with your actual RFID reader logic
    import random
    # Simulate detecting one of the known tags
    if random.random() > 0.5:
        tag_id = random.choice(list(known_tags.keys()))
        print(f"Simulated detection of tag: {tag_id}")
        return [tag_id]
    return []

# --- Main Logic ---
def run():
    """Main application loop."""
    print("Starting IIoT Inventory System...")
    connect_wifi()
    mqtt_client = connect_mqtt()

    # This will store the last seen tags to detect entry/exit events
    last_seen_tags = set()
    
    print("Starting scan loop...")
    while True:
        try:
            current_tags = set(read_rfid_tags())
            
            # Detect new tags (entered)
            entered_tags = current_tags - last_seen_tags
            for tag_id in entered_tags:
                publish_event(mqtt_client, tag_id, "entered")

            # Detect removed tags (exited)
            exited_tags = last_seen_tags - current_tags
            for tag_id in exited_tags:
                publish_event(mqtt_client, tag_id, "exited")

            last_seen_tags = current_tags
            
            # Check for MQTT messages if you have subscriptions
            mqtt_client.check_msg() 

            # Adjust sleep time based on your needs
            time.sleep(2) 

        except (OSError, Exception) as e:
            print(f"An error occurred: {e}. Reconnecting...")
            # Simple reconnection logic
            time.sleep(5)
            mqtt_client = connect_mqtt()


def publish_event(client, tag_id, status):
    """Formats and publishes an inventory event to MQTT."""
    timestamp = time.time() # This will be a Unix timestamp
    payload = {
        "tag_id": tag_id,
        "item_name": known_tags.get(tag_id, "Unknown"),
        "timestamp": timestamp,
        "status": status,
        "location": "Gate A" # Or get from a sensor
    }
    
    try:
        client.publish(MQTT_TOPIC, json.dumps(payload))
        print(f"Published: {payload}")
    except Exception as e:
        print(f"Failed to publish MQTT message: {e}")


# --- Program Entry Point ---
if __name__ == "__main__":
    run()
