import cv2
import urllib.request
import numpy as np
import time
import threading
import ollama
from ultralytics import YOLO

# 1. Initialize YOLO
model = YOLO('yolo11s.pt') 

url = 'http://192.168.4.1/cam-hi.jpg'

latest_analysis_status = "Press 'c' to crop workpiece & analyze locally"
current_task_id = 0 

def inspect_workpiece(crop_image, task_id):
    global latest_analysis_status, current_task_id
    try:
        if task_id != current_task_id:
            return

        # Convert and slightly compress the image for faster local inference
        _, buffer = cv2.imencode('.jpg', crop_image, [cv2.IMWRITE_JPEG_QUALITY, 80])
        image_bytes = buffer.tobytes()
        
        # --- THE NEW ANALYTICAL PROMPT ---
        prompt = """
        You are an expert robotic manufacturing AI controlling a 6-DOF arm. 
        Analyze this cropped image of the workspace and provide a brief text report structured exactly like this:
        
        1. Identification: What is this object? Is it a piece of interest (metal blank, machined part) or a foreign obstacle that should be removed?
        2. Current State: What has already been done to it? (e.g., untreated, already drilled, scratched).
        3. Action & Tool: What should the robotic arm do next, and which tool should it use (gripper, drill_head, inspection_camera)?
        4. Required Input: If the piece needs drilling or further processing, ask the operator for the necessary missing information (e.g., 'Please provide the number of holes and their X/Y coordinates').
        """
        
        # Call Moondream WITHOUT the json format constraint so it speaks in text
        response = ollama.chat(
            model='moondream',
            messages=[{
                'role': 'user',
                'content': prompt,
                'images': [image_bytes]
            }]
        )
        
        if task_id == current_task_id:
            ai_output = response['message']['content'].strip()
            
            # Since the text is too long for the video feed, we print it nicely to the terminal
            print("\n" + "="*50)
            print(f"--- WORKPIECE ANALYSIS (TASK #{task_id}) ---")
            print("="*50)
            print(ai_output)
            print("="*50 + "\n")
            
            # Update the camera feed with a simple status message
            latest_analysis_status = f"Task #{task_id} Complete. See terminal for full report."

    except Exception as e:
        if task_id == current_task_id:
            latest_analysis_status = "Local Inference failed. Check terminal."
            print(f"\nError during Ollama inference: {e}")

print("Connecting to stream... Press 'c' to crop & analyze, 'q' to quit.")

while True:
    try:
        img_resp = urllib.request.urlopen(url, timeout=5)
        imgnp = np.array(bytearray(img_resp.read()), dtype=np.uint8)
        frame = cv2.imdecode(imgnp, -1)
        
        if frame is not None:
            results = model(frame, stream=True, conf=0.10, verbose=False)
            annotated_frame = frame.copy()
            
            largest_box = None
            max_area = 0
            
            for r in results:
                annotated_frame = r.plot()
                for box in r.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    area = (x2 - x1) * (y2 - y1)
                    if area > max_area:
                        max_area = area
                        largest_box = (x1, y1, x2, y2)
            
            if largest_box is not None:
                x1, y1, x2, y2 = largest_box
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 255, 255), 3)
                cv2.putText(annotated_frame, "TARGET WORKPIECE", (x1, y1 - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
            else:
                h, w = frame.shape[:2]
                center_x, center_y = w // 2, h // 2
                x1, y1 = center_x - 150, center_y - 150
                x2, y2 = center_x + 150, center_y + 150
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                cv2.putText(annotated_frame, "CENTER FALLBACK ZONE", (x1, y1 - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
            
            # Draw the UI dashboard at the top
            cv2.rectangle(annotated_frame, (0, 0), (annotated_frame.shape[1], 30), (0, 0, 0), -1)
            cv2.putText(annotated_frame, latest_analysis_status, (10, 20), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

            cv2.imshow('Automated Workpiece Inspection', annotated_frame)
            
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            break
            
        elif key == ord('c'):
            current_task_id += 1
            print(f"\nIsolating workpiece and starting Task #{current_task_id} on local AI...")
            latest_analysis_status = f"Running Analysis (Task #{current_task_id})... please wait."
            
            if largest_box is not None:
                x1, y1, x2, y2 = largest_box
            else:
                print("YOLO failed. Grabbing center fallback zone.")
                h, w = frame.shape[:2]
                center_x, center_y = w // 2, h // 2
                x1, y1 = center_x - 150, center_y - 150
                x2, y2 = center_x + 150, center_y + 150

            h, w = frame.shape[:2]
            px1, py1 = max(0, x1 - 10), max(0, y1 - 10)
            px2, py2 = min(w, x2 + 10), min(h, y2 + 10)
            
            workpiece_crop = frame[py1:py2, px1:px2]
            cv2.imshow('Isolated Workpiece', workpiece_crop)
            
            threading.Thread(target=inspect_workpiece, args=(workpiece_crop.copy(), current_task_id)).start()
                
    except urllib.error.URLError:
        print("Waiting for ESP32-CAM stream...")
        time.sleep(2)
    except Exception as e:
        print(f"Loop Error: {e}")
        time.sleep(1)

cv2.destroy