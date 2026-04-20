import serial
import joblib
import numpy as np
import pyautogui
import time
import sys

# 1. Setup - Using your specific Mac port
ser = serial.Serial('/dev/cu.usbmodem2017_2_251', 115200, timeout=1) 
model = joblib.load('gesture_model.pkl')
window_size = 10

# Failsafe: Move mouse to top-left corner of screen to abort
pyautogui.FAILSAFE = True

print("--- System Live: Gesture Control Optimized ---")
print("Flick Threshold: > 500 | Hover Range: 100-400")
print("Press 'Ctrl + C' to STOP | Mouse to Top-Left for EMERGENCY STOP")

buffer = []

try:
    while True:
        if ser.in_waiting > 0:
            line = ser.readline().decode('utf-8').strip()
            if line.replace('.','',1).isdigit():
                val = float(line)
                buffer.append(val)

            if len(buffer) >= window_size:
                mean_val = np.mean(buffer)
                std_val = np.std(buffer)
                max_val = np.max(buffer)
                
                features = np.array([[mean_val, std_val, max_val]])
                
                # --- SENSITIVITY CONTROL LOGIC ---
                
                # 1. Deadzone: If there's barely any signal, it's definitely Idle (0)
                if max_val < 50:
                    prediction = 0
                else:
                    # Get the SVM's prediction
                    prediction = model.predict(features)[0]

                    # 2. Confidence Guard: 
                    # If SVM thinks it's a Flick but the signal is too weak (< 500), 
                    # it's just a noisy Hover.      
                    if prediction == 1 and max_val < 600:
                        prediction = 2 # Downgrade to Hover
                    
                    # 3. High-Pass: If max_val is huge (> 600), it's likely a Flick
                    # even if the SVM is unsure.
                    elif max_val > 600:
                        prediction = 1

                # --- ACTION LOGIC ---
                if prediction == 1: # FLICK
                    print(f">>> GESTURE: FLICK (Max: {max_val:.0f}) - Toggling Play/Pause")
                    pyautogui.press('space') 
                    time.sleep(1.2) # Increased cooldown to prevent double-pausing
                
                elif prediction == 2: # HOVER
                    print(f">>> GESTURE: HOVER (Mean: {mean_val:.0f}) - Increasing Volume")
                    pyautogui.press('up')
                    time.sleep(0.3) # Slight delay for smooth volume increments
                
                # Clear buffer for the next window of data
                buffer = []

except KeyboardInterrupt:
    print("\n--- Operation Stopped by User ---")
finally:
    ser.close()
    print("Serial port closed safely.")
    sys.exit()