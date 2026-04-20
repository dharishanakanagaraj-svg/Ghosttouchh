import serial
import csv
import time

# Update 'COM3' to your actual port (e.g., 'COM5' or '/dev/ttyUSB0')
ser = serial.Serial('/dev/cu.usbmodem2017_2_251', 115200, timeout=1)
time.sleep(2) # Wait for connection to stabilize

filename = "gestures.csv"

print("Starting Data Collection...")
print("Commands: 0 = Idle, 1 = Flick, 2 = Hover, q = Quit")

with open(filename, mode='a', newline='') as file:
    writer = csv.writer(file)
    # If the file is empty, write the header
    # writer.writerow(["label", "value"]) 

    while True:
        label = input("Enter Label (0/1/2) or 'q' to stop: ")
        if label == 'q':
            break
            
        print(f"Recording label {label} for 30seconds... GO!")
        start_time = time.time()
        
        while time.time() - start_time < 30:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8').strip()
                if line:
                    writer.writerow([label, line])
        
        print("Done recording this batch.")

ser.close()