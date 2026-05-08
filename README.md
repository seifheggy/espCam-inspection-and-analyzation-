# espCam-inspection-and-analyzation-

## Setup Instructions

### 1. Flash the Camera
1. Open the `.ino` file in the Arduino IDE.
2. Select the **AI Thinker ESP32-CAM** board.
3. Upload the code to your ESP32-CAM using an FTDI programmer.
4. Power the ESP32-CAM independently. It will instantly broadcast its Wi-Fi network.

### 2. Prepare the PC Environment
1. Install [Ollama](https://ollama.com/) to run the AI locally.
2. Open a terminal and download the Moondream vision model:
   ```bash
   ollama run moondream
3. Install the required Python libraries:
   ```bash
   pip install opencv-python numpy ollama ultralytics

## Usage

### 1.Connect: Disconnect your PC from your home internet and connect to the camera's Wi-Fi network:
SSID: ESP32-CAM_AP
Password: 12345678

### 2.Run: Execute the Python script:

    ```bash
    inspection.py

Operate: * A window will open showing the live camera feed.
Place a workpiece under the camera until the yellow YOLO targeting box appears.
Press c to capture and analyze the workpiece. Read the AI's instructions in your terminal.
Press q to quit the application.
