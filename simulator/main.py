# main.py - PC-based Simulator for IIoT Inventory System
#
# This script simulates the ESP32 firmware for testing the cloud backend and dashboard.
# It sends mock RFID scan data to an MQTT broker.
#
# To run this script, you need the paho-mqtt library:
# pip install paho-mqtt

import time
import json
import random
import paho.mqtt.client as mqtt

# --- Configuration ---
# MQTT Broker settings (using a public broker for testing)
MQTT_BROKER = "test.mosquitto.org"
MQTT_PORT = 1883
MQTT_TOPIC = "iot-inventory/events"
CLIENT_ID = f"pc-simulator-{random.randint(0, 1000)}"

# --- Mock Data ---
KNOWN_TAGS = {
    "E200341201": "HP Laptop",
    "E200341202": "Dell Monitor",
    "E200341203": "Logitech Mouse",
    "E200341204": "Mechanical Keyboard",
    "E200341205": "USB-C Hub",
    "E200341206": "Power Adapter"
}
TAG_IDs = list(KNOWN_TAGS.keys())

# --- MQTT Functions ---

def on_connect(client, userdata, flags, rc):
    """Callback for when the client connects to the broker."""
    if rc == 0:
        print("Connected to MQTT Broker!")
    else:
        print(f"Failed to connect, return code {rc}\n")

def create_mqtt_client():
    """Creates and configures an MQTT client."""
    # For paho-mqtt v2.0.0+, the callback API version must be specified.
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, CLIENT_ID)
    client.on_connect = on_connect
    try:
        client.connect(MQTT_BROKER, MQTT_PORT)
    except Exception as e:
        print(f"Error connecting to MQTT broker: {e}")
        return None
    return client

# --- Main Simulation Logic ---

def run_simulation(client):
    """Runs the main simulation loop."""
    # This set tracks which items are currently "in the store".
    inventory = set()
    print("Starting inventory simulation...")
    print("Press Ctrl+C to stop.")

    while True:
        try:
            # Simulate a random event: an item enters or leaves.
            # 50% chance of a change happening in any given cycle.
            if random.random() < 0.5:
                # Pick a random tag.
                tag_id = random.choice(TAG_IDs)

                # If the item is already in inventory, it might leave.
                if tag_id in inventory and random.random() < 0.4: # 40% chance of leaving
                    status = "exited"
                    inventory.remove(tag_id)
                # If the item is not in inventory, it might enter.
                elif tag_id not in inventory:
                    status = "entered"
                    inventory.add(tag_id)
                else:
                    # No change for this tag
                    continue

                # Publish the event to the MQTT topic.
                publish_event(client, tag_id, status)

            # Wait for a few seconds before the next event.
            time.sleep(random.uniform(1, 4))

        except KeyboardInterrupt:
            print("\nSimulation stopped.")
            break
        except Exception as e:
            print(f"An error occurred: {e}")
            time.sleep(5)


def publish_event(client, tag_id, status):
    """Formats and publishes an inventory event to MQTT."""
    payload = {
        "tag_id": tag_id,
        "item_name": KNOWN_TAGS.get(tag_id, "Unknown"),
        "timestamp": time.time(),
        "status": status,
        "location": "Gate A"
    }
    # Convert to JSON and publish.
    result = client.publish(MQTT_TOPIC, json.dumps(payload))
    # Check if publish was successful.
    if result[0] == 0:
        print(f"Published: {status.capitalize()} -> {KNOWN_TAGS[tag_id]} ({tag_id})")
    else:
        print(f"Failed to send message to topic {MQTT_TOPIC}")


# --- Program Entry Point ---
if __name__ == "__main__":
    mqtt_client = create_mqtt_client()
    if mqtt_client:
        # Start the network loop in a separate thread.
        mqtt_client.loop_start()
        # Run the simulation in the main thread.
        run_simulation(mqtt_client)
        # Stop the network loop.
        mqtt_client.loop_stop()
