from flask import Flask, request, jsonify
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)

import os
import random

# Create Flask app
app = Flask(__name__)

# Secret key for JWT
app.config["JWT_SECRET_KEY"] = "super-secret-key"

jwt = JWTManager(app)

# Folder for sensor configs
CONFIG_DIR = "configs"

# Store invalidated tokens
BLACKLIST = set()

# Fake users database
USERS = {
    "user1": {
        "password": "parola1",
        "role": "admin"
    },
    "user2": {
        "password": "parola2",
        "role": "owner"
    },
    "user3": {
        "password": "parola3",
        "role": "owner"
    }
}

# Simulated sensors
SENSORS = {
    "sensor1": "temperature",
    "sensor2": "humidity",
    "sensor3": "pressure"
}


# Create config file path
def get_config_path(sensor_id):
    return os.path.join(CONFIG_DIR, f"{sensor_id}_config.txt")


# Check if token is blacklisted
@jwt.token_in_blocklist_loader
def check_if_token_revoked(jwt_header, jwt_payload):
    return jwt_payload["jti"] in BLACKLIST


# Home route
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Secure IoT REST API"
    })


# LOGIN
@app.route("/auth", methods=["POST"])
def login():

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Missing JSON body"
        }), 400

    username = data.get("username")
    password = data.get("password")

    # Validate username
    if username not in USERS:
        return jsonify({
            "error": "Invalid username"
        }), 401

    # Validate password
    if USERS[username]["password"] != password:
        return jsonify({
            "error": "Invalid password"
        }), 401

    role = USERS[username]["role"]

    # Create JWT token
    access_token = create_access_token(
        identity=username,
        additional_claims={
            "role": role
        }
    )

    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "role": role
    })


# Validate JWT
@app.route("/auth/jwtStore", methods=["GET"])
@jwt_required()
def validate_token():

    username = get_jwt_identity()
    claims = get_jwt()

    return jsonify({
        "message": "Token is valid",
        "username": username,
        "role": claims["role"]
    })


# Logout
@app.route("/auth/jwtStore", methods=["DELETE"])
@jwt_required()
def logout():

    jwt_data = get_jwt()

    # Add token to blacklist
    BLACKLIST.add(jwt_data["jti"])

    return jsonify({
        "message": "Logout successful"
    })


# GET sensor value
@app.route("/sensors/<sensor_id>", methods=["GET"])
@jwt_required()
def read_sensor(sensor_id):

    claims = get_jwt()
    role = claims["role"]

    # owner and admin can read
    if role not in ["owner", "admin"]:
        return jsonify({
            "error": "Access denied"
        }), 403

    if sensor_id not in SENSORS:
        return jsonify({
            "error": "Sensor not found"
        }), 404

    sensor_type = SENSORS[sensor_id]

    # Generate fake sensor values
    if sensor_type == "temperature":
        value = round(random.uniform(18, 30), 2)
        unit = "Celsius"

    elif sensor_type == "humidity":
        value = round(random.uniform(30, 80), 2)
        unit = "%"

    elif sensor_type == "pressure":
        value = round(random.uniform(980, 1050), 2)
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


# POST config
@app.route("/sensors/<sensor_id>/config", methods=["POST"])
@jwt_required()
def create_config(sensor_id):

    claims = get_jwt()
    role = claims["role"]

    # Only admin can create configs
    if role != "admin":
        return jsonify({
            "error": "Access denied"
        }), 403

    config_path = get_config_path(sensor_id)

    if os.path.exists(config_path):
        return jsonify({
            "error": "Configuration already exists"
        }), 409

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Missing JSON body"
        }), 400

    scale = data.get("scale", "default")
    interval = data.get("interval", "1000ms")

    with open(config_path, "w", encoding="utf-8") as file:
        file.write(f"scale={scale}\n")
        file.write(f"interval={interval}\n")

    return jsonify({
        "message": "Configuration created"
    }), 201


# PUT config
@app.route("/sensors/<sensor_id>/config", methods=["PUT"])
@jwt_required()
def update_config(sensor_id):

    claims = get_jwt()
    role = claims["role"]

    # Only admin can update configs
    if role != "admin":
        return jsonify({
            "error": "Access denied"
        }), 403

    config_path = get_config_path(sensor_id)

    if not os.path.exists(config_path):
        return jsonify({
            "error": "Configuration does not exist"
        }), 409

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Missing JSON body"
        }), 400

    scale = data.get("scale", "default")
    interval = data.get("interval", "1000ms")

    with open(config_path, "w", encoding="utf-8") as file:
        file.write(f"scale={scale}\n")
        file.write(f"interval={interval}\n")

    return jsonify({
        "message": "Configuration updated"
    })


# DELETE config
@app.route("/sensors/<sensor_id>/config", methods=["DELETE"])
@jwt_required()
def delete_config(sensor_id):

    claims = get_jwt()
    role = claims["role"]

    # Only admin can delete configs
    if role != "admin":
        return jsonify({
            "error": "Access denied"
        }), 403

    config_path = get_config_path(sensor_id)

    if not os.path.exists(config_path):
        return jsonify({
            "error": "Configuration not found"
        }), 404

    os.remove(config_path)

    return jsonify({
        "message": "Configuration deleted"
    })


# Start server
if __name__ == "__main__":

    os.makedirs(CONFIG_DIR, exist_ok=True)

    app.run(debug=True)