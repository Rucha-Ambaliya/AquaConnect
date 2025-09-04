import serial
import requests
import time

# --- Configuration ---
ARDUINO_SERIAL_PORT = 'COM5'
BAUD_RATE = 9600

# The URL of your local Flask server's endpoint
FLASK_APP_URL = 'http://127.0.0.1:5000/receive_data'

# Sensor calibration values
DRY_VALUE = 1007  # Raw analog value when the sensor is dry
WET_VALUE = 636   # Raw analog value when the sensor is wet/submerged

print(f"Connecting to Arduino on {ARDUINO_SERIAL_PORT}...")

try:
    ser = serial.Serial(ARDUINO_SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)

    print("Connection established. Reading data from Arduino...")
    
    while True:
        line = ser.readline().decode('utf-8').strip()

        if not line.startswith("L:"):
            print(f"Ignoring debug message: {line}")
            continue

        print(f"Received from Arduino: {line}")
        
        data = {}
        parts = line.split(',')
        for part in parts:
            try:
                key, value = part.split(':')
                data[key.strip()] = value.strip()
            except ValueError:
                print(f"Skipping malformed part: {part}")
                continue

        try:
            # The Arduino already calculated the water level percentage.
            # We simply read and use that value.
            water_level_percent = int(data.get('L'))
            
            # Clamp the value to ensure it's within a valid range
            water_level_percent = max(0, min(100, water_level_percent))

            # Soil Moisture Logic
            moisture_raw = int(data.get('M'))
            moisture_percent = ((DRY_VALUE - moisture_raw) / (DRY_VALUE - WET_VALUE)) * 100
            moisture_percent = max(0, min(100, moisture_percent))
            
            processed_data = {
                "water_level": water_level_percent,
                "moisture": round(moisture_percent)
            }
            
            print(f"Processed data for Flask: {processed_data}")

        except (ValueError, KeyError) as e:
            print(f"Error parsing data: {e}. Skipping transmission.")
            continue

        try:
            response = requests.post(FLASK_APP_URL, json=processed_data, timeout=5)
            if response.status_code == 200:
                print("Data successfully sent to Flask app.")
            else:
                print(f"Failed to send data. Server responded with status code: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"Could not connect to Flask app: {e}")

except serial.SerialException as e:
    print(f"Error: Could not open serial port {ARDUINO_SERIAL_PORT}. Please check if the Arduino is connected and the port is correct.")
    print(e)
    
finally:
    if 'ser' in locals() and ser.is_open:
        ser.close()
        print("Serial port closed.")