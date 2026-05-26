from flask import Flask, request, jsonify
import os
import random

# Create Flask app
app = Flask(__name__)

# Folder where sensor configuration files are stored
CONFIG_DIR = "configs"

# Simulated sensors
SENSORS = {
    "sensor1": "temperature",
    "sensor2": "humidity",
    "sensor3": "pressure"
}


# Helper function for sensor config file path
def get_config_path(sensor_id):
    return os.path.join(CONFIG_DIR, f"{sensor_id}_config.txt")


# Home route with basic API info
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "IoT RESTful Sensor API",
        "endpoints": [
            "GET /sensors/<sensor_id>",
            "POST /sensors/<sensor_id>/config",
            "PUT /sensors/<sensor_id>/config"
        ]
    })


# GET method: read a simulated value from a sensor
@app.route("/sensors/<sensor_id>", methods=["GET"])
def read_sensor(sensor_id):
    # Check if sensor exists
    if sensor_id not in SENSORS:
        return jsonify({
            "error": "Sensor not found",
            "details": f"Sensor '{sensor_id}' does not exist."
        }), 404

    sensor_type = SENSORS[sensor_id]

    # Generate fake values depending on sensor type
    if sensor_type == "temperature":
        value = round(random.uniform(18.0, 30.0), 2)
        unit = "Celsius"
    elif sensor_type == "humidity":
        value = round(random.uniform(30.0, 80.0), 2)
        unit = "%"
    elif sensor_type == "pressure":
        value = round(random.uniform(980.0, 1050.0), 2)
        unit = "hPa"
    else:
        value = 0
        unit = "unknown"

    return jsonify({
        "sensor_id": sensor_id,
        "sensor_type": sensor_type,
        "value": value,
        "unit": unit
    })


# POST method: create configuration file for a sensor
@app.route("/sensors/<sensor_id>/config", methods=["POST"])
def create_sensor_config(sensor_id):
    # Check if sensor exists
    if sensor_id not in SENSORS:
        return jsonify({
            "error": "Sensor not found",
            "details": f"Sensor '{sensor_id}' does not exist."
        }), 404

    config_path = get_config_path(sensor_id)

    # POST should not recreate an existing config file
    if os.path.exists(config_path):
        return jsonify({
            "error": "Configuration already exists",
            "details": "Use PUT if you want to replace the existing configuration."
        }), 409

    data = request.get_json()

    # Check if JSON body exists
    if not data:
        return jsonify({
            "error": "Missing JSON body",
            "details": "Please provide configuration data."
        }), 400

    # Example config fields
    scale = data.get("scale", "default")
    interval = data.get("interval", "1000ms")

    # Save config in a simple text file
    with open(config_path, "w", encoding="utf-8") as file:
        file.write(f"sensor_id={sensor_id}\n")
        file.write(f"sensor_type={SENSORS[sensor_id]}\n")
        file.write(f"scale={scale}\n")
        file.write(f"interval={interval}\n")

    return jsonify({
        "message": "Configuration file created",
        "sensor_id": sensor_id,
        "config_file": f"{sensor_id}_config.txt",
        "scale": scale,
        "interval": interval
    }), 201


# PUT method: replace existing configuration file
@app.route("/sensors/<sensor_id>/config", methods=["PUT"])
def replace_sensor_config(sensor_id):
    # Check if sensor exists
    if sensor_id not in SENSORS:
        return jsonify({
            "error": "Sensor not found",
            "details": f"Sensor '{sensor_id}' does not exist."
        }), 404

    config_path = get_config_path(sensor_id)

    # PUT should not create a new config if it does not exist
    if not os.path.exists(config_path):
        return jsonify({
            "error": "Configuration does not exist",
            "details": "Create the configuration first using POST."
        }), 409

    data = request.get_json()

    # Check if JSON body exists
    if not data:
        return jsonify({
            "error": "Missing JSON body",
            "details": "Please provide new configuration data."
        }), 400

    scale = data.get("scale", "default")
    interval = data.get("interval", "1000ms")

    # Replace old config with new config
    with open(config_path, "w", encoding="utf-8") as file:
        file.write(f"sensor_id={sensor_id}\n")
        file.write(f"sensor_type={SENSORS[sensor_id]}\n")
        file.write(f"scale={scale}\n")
        file.write(f"interval={interval}\n")

    return jsonify({
        "message": "Configuration file replaced",
        "sensor_id": sensor_id,
        "config_file": f"{sensor_id}_config.txt",
        "scale": scale,
        "interval": interval
    })


# Start server
if __name__ == "__main__":
    # Create configs folder if missing
    os.makedirs(CONFIG_DIR, exist_ok=True)

    # Run Flask app
    app.run(debug=True)