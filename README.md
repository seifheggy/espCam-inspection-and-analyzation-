# ESP32-CAM workpiece inspection

Point a small Wi-Fi camera at a workpiece, press a key, and an AI model running **on your own PC** describes what it sees and suggests the next step. No cloud service is used.

It was written as the "eyes" of a 6-axis robot arm: the AI is asked what the part is, what has already been done to it, and which tool the arm should use next.

> [!NOTE]
> This is a prototype. It gives **written advice only**. No robot arm is connected to it and it moves nothing. The detector and the AI are general-purpose models that were not trained on machined parts, so check their answers before acting on them.

<p align="center"><img src="docs/images/screen-illustration.svg" width="520" alt="Illustration of the live camera window with a yellow box around the workpiece"></p>

## How it works

```mermaid
flowchart LR
  A[ESP32-CAM<br/>800 x 600 photos] -->|its own Wi-Fi| B[inspection.py<br/>on the PC]
  B --> C[YOLO11s<br/>finds objects]
  C -->|largest box, or the<br/>centre if none| D[Crop when you press C]
  D --> E[Moondream in Ollama<br/>looks at the crop]
  E --> F[Report in the terminal]
```

The report has four parts: **identification**, **current state**, **action and tool**, and **information still needed** (for example, hole positions).

## What you need

- ESP32-CAM board (AI Thinker) and an FTDI/USB-serial programmer
- A stable 5 V supply for the board
- A PC with Python 3, [Ollama](https://ollama.com/) and Wi-Fi
- Arduino IDE with the ESP32 board package and the [`esp32cam`](https://github.com/yoursunny/esp32cam) library

## Guide

### 1. Upload the camera code

<p align="center"><img src="docs/images/flash-wiring.svg" width="560" alt="Wiring between the FTDI programmer and the ESP32-CAM for uploading"></p>

1. Open `CameraWebServertestap.ino` in the Arduino IDE.
2. Choose the **AI Thinker ESP32-CAM** board.
3. Connect GPIO0 to GND, press RESET, and upload.
4. Remove the GPIO0 jumper and press RESET. The serial monitor (115200) should show `CAMERA OK` and `Access Point started!`.

### 2. Prepare the PC, while it still has internet

```bash
pip install opencv-python numpy ollama ultralytics
ollama pull moondream
python -c "from ultralytics import YOLO; YOLO('yolo11s.pt')"
```

The last line downloads the detector. Do it now, because the PC has no internet while it is on the camera's Wi-Fi.

### 3. Run it

1. Connect the PC to the camera's Wi-Fi:

   | Network | Password |
   |---|---|
   | `ESP32-CAM_AP` | `12345678` |

   This is only an example password and it is public. Change `AP_SSID` and `AP_PASS` at the top of the `.ino` file before real use.
2. Start the script: `python inspection.py`
3. Put a part under the camera.

| What you see or press | Meaning |
|---|---|
| Yellow box | The largest detected object: this is what will be analysed |
| Red box | Nothing detected: the centre of the picture will be used |
| **C** | Crop and analyse. The report appears in the terminal |
| **Q** | Quit |

### If something goes wrong

| Problem | Try |
|---|---|
| `Waiting for ESP32-CAM stream...` | Check that the PC is on `ESP32-CAM_AP`, then open `http://192.168.4.1/cam-hi.jpg` in a browser |
| `CAMERA FAIL, retrying...` on the serial monitor | Reseat the camera ribbon and use a stronger 5 V supply |
| `Local Inference failed` | Make sure Ollama is running and `ollama list` shows `moondream` |
| Upload doesn't start | Check the GPIO0 jumper, press RESET, and swap TX/RX if needed |

## Progress report

Based on the files in this repository, last changed in June 2026.

| Part | State |
|---|---|
| Camera with its own Wi-Fi | Code written |
| Live view with object detection | Code written |
| Local AI report on a cropped part | Code written |
| Detector trained on real workpieces | Not started |
| Connection to a robot arm | Not started |
| Photos and measured accuracy | Not recorded here |

**Known issue:** `inspection.py` ends with `cv2.destroy`, an incomplete `cv2.destroyAllWindows()`. Pressing **Q** therefore ends with an error message, after the work is done.

**Next steps**

- [ ] Fix the last line of `inspection.py`
- [ ] Add photos of the real set-up and sample reports
- [ ] Train the detector on your own parts
- [ ] Ask the AI for a fixed format (such as JSON) that a robot could read

## Files

| File | What it is |
|---|---|
| `CameraWebServertestap.ino` | Camera code: creates the Wi-Fi network and serves `/cam-hi.jpg` |
| `inspection.py` | PC program: live view, detection and AI report |
| `docs/images/` | Pictures used on this page |
