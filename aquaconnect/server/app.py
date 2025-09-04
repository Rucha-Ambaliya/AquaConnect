from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# A simple in-memory store for the latest sensor data
sensor_data = {}

@app.route('/receive_data', methods=['POST'])
def receive_data():
    """Endpoint to receive sensor data from the Python bridge script."""
    global sensor_data
    try:
        # The data sent from the Python script is a JSON object
        data = request.json
        if data:
            print(f"Received data: {data}")
            
            # Store the data in the global variable
            sensor_data = data
            
            # Example: save to a text file for later use
            with open('sensor_log.txt', 'a') as f:
                f.write(f"{data}\n")
            
            return jsonify({"status": "success", "message": "Data received"}), 200
        else:
            return jsonify({"status": "error", "message": "No data received"}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/get_data', methods=['GET'])
def get_data():
    """Endpoint to get the latest sensor data."""
    print("sensordata", sensor_data)
    return jsonify(sensor_data), 200

# --- New Routes for Specific Data Points ---

@app.route('/get_water_level', methods=['GET'])
def get_water_level():
    """Endpoint to get the latest water level data."""
    water_level = sensor_data.get('water_level', 'N/A')
    return jsonify({'water_level': water_level}), 200

@app.route('/get_humidity', methods=['GET'])
def get_humidity():
    """Endpoint to get the latest humidity data."""
    humidity = sensor_data.get('humidity', 'N/A')
    return jsonify({'humidity': humidity}), 200

@app.route('/get_temperature', methods=['GET'])
def get_temperature():
    """Endpoint to get the latest temperature data."""
    temperature = sensor_data.get('temperature', 'N/A')
    return jsonify({'temperature': temperature}), 200

if __name__ == '__main__':
    # Run the Flask app on localhost (127.0.0.1) and port 5000
    app.run(host='127.0.0.1', port=5000)