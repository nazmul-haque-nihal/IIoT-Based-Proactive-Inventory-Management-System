# IIoT-Based Proactive Inventory Management System
<img width="808" height="730" alt="Screenshot_20251216_144659" src="https://github.com/user-attachments/assets/2ed9154e-a6e5-4833-982c-a0a27a72f07b" />

Welcome to the IIoT-Based Proactive Inventory Management System project. This repository contains all the software needed to run a complete, end-to-end inventory tracking system using RFID, a cloud database, and a real-time web dashboard.

This project is divided into three main components:
1.  **Backend Service (`/backend`)**: A Node.js application that acts as a bridge between the MQTT broker (which receives data from IoT devices) and the Firebase Realtime Database.
2.  **IoT Simulator (`/simulator`)**: A Python script that simulates an ESP32/RFID reader. It sends mock inventory data to the cloud, allowing you to test the entire system without any physical hardware.
3.  **Web Dashboard (`/dashboard`)**: A React application that provides a real-time web interface to view the current inventory, see event logs, and monitor statistics.

An additional `/firmware` directory contains the MicroPython code ready to be deployed to a physical ESP32.

## System Architecture

The components work together as follows:

```
[IoT Device]      [Cloud Services]          [User Interface]
+----------+      +--------------+          +----------------+
|          |      |              |          |                |
| Simulator|      |  MQTT Broker |          |   Web Browser  |
|    or    | ===> |(test.mosquitto)| ===> |   (React App)  |
| ESP32    |      |              |      |         |        |
|          |      +--------------+      |         |        |
+----------+             |              |         |        |
                       |              |         |        |
                       v              |         v        |
                  +----------+      +----------------+
                  |          |      |                |
                  | Backend  |      |    Firebase    |
                  | (Node.js)| <==> | Realtime DB    |
                  |          |      |                |
                  +----------+      +----------------+
```

## Setup and Running the Project

Follow these steps in order. You will need **three separate terminal windows** to run all the components simultaneously.

### Step 1: Set Up the Backend Service

The backend is the most critical piece. It must be running to collect and store data.

Detailed instructions are in the backend's own README file.

➡️ **[Follow the Backend Setup Instructions](./backend/README.md)**

Once you have completed those steps, leave the backend service running in its terminal (`npm start`) and proceed to the next step.

### Step 2: Set Up the Web Dashboard

The dashboard is the user interface. You must configure it to connect to your Firebase project.

1.  **Navigate to the dashboard directory:**
    ```bash
    cd iot-inventory-system/dashboard
    ```

2.  **Configure Firebase:**
    - Open the `src/firebase.js` file in a text editor.
    - Follow the instructions in the file's comments to get your **web app's** Firebase configuration credentials.
    - Paste your configuration object into `src/firebase.js`.

3.  **Install Dependencies:**
    ```bash
    npm install
    ```

### Step 3: Set Up the Simulator

The simulator will generate the data that your backend and dashboard will use.

1.  **Navigate to the simulator directory (in a new terminal):**
    ```bash
    cd iot-inventory-system/simulator
    ```

2.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

### Step 4: Run the Full System!

You should now have everything set up. Use three separate terminals:

1.  **Terminal 1 (Backend):** Navigate to `iot-inventory-system/backend` and run:
    ```bash
    npm start
    ```
    *(You should have already done this in Step 1).*

2.  **Terminal 2 (Dashboard):** Navigate to `iot-inventory-system/dashboard` and run:
    ```bash
    npm start
    ```
    This will start the React development server and should automatically open a new tab in your web browser pointing to `http://localhost:3000`.

3.  **Terminal 3 (Simulator):** Navigate to `iot-inventory-system/simulator` and run:
    ```bash
    python main.py
    ```

**You should now see events being logged in the simulator's terminal, the backend's terminal, and watch the dashboard update in your browser in real time!**

---

## Next Steps: Deploying to Real Hardware (ESP32)

Once you have the physical hardware, you can replace the Python simulator with your ESP32.

1.  **Edit the Firmware:**
    - Open `firmware/main.py`.
    - Update the `WIFI_SSID` and `WIFI_PASSWORD` with your network credentials.
    - **Crucially**, replace the simulated `read_rfid_tags()` function with the actual code for your specific RFID reader module. You will need to find the appropriate MicroPython library for your hardware (e.g., for an MFRC522 or a UART-based UHF reader).

2.  **Flash to ESP32:**
    - Use a tool like [Thonny IDE](https://thonny.org/) to connect to your ESP32, upload the `main.py` file, and run it.

As long as the ESP32 is on the same network and sending data in the correct JSON format, the backend and dashboard will work with it exactly as they did with the simulator.
