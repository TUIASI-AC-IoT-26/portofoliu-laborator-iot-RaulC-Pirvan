from flask import Flask, request, jsonify
import os
import uuid

# Create Flask app
app = Flask(__name__)

# Folder where all files will be stored
FILES_DIR = "files"


# Helper function to build full file path
def get_file_path(filename):
    return os.path.join(FILES_DIR, filename)


# Home route with API info
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "RESTful file manager API",
        "endpoints": [
            "GET /files",
            "GET /files/<filename>",
            "POST /files",
            "POST /files/<filename>",
            "PUT /files/<filename>",
            "DELETE /files/<filename>"
        ]
    })


# Return all files from directory
@app.route("/files", methods=["GET"])
def list_files():
    files = os.listdir(FILES_DIR)
    return jsonify({"files": files})


# Read content from a specific file
@app.route("/files/<filename>", methods=["GET"])
def read_file(filename):
    file_path = get_file_path(filename)

    # Check if file exists
    if not os.path.exists(file_path):
        return jsonify({"error": "File not found"}), 404

    # Open and read file content
    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()

    return jsonify({
        "filename": filename,
        "content": content
    })


# Create a new file with custom filename
@app.route("/files/<filename>", methods=["POST"])
def create_file_with_name(filename):
    file_path = get_file_path(filename)

    # Prevent overwriting existing files
    if os.path.exists(file_path):
        return jsonify({"error": "File already exists"}), 409

    # Get JSON data from request
    data = request.get_json()

    # Check if content was provided
    if not data or "content" not in data:
        return jsonify({"error": "Missing content"}), 400

    # Create file and write content
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(data["content"])

    return jsonify({
        "message": "File created",
        "filename": filename
    }), 201


# Create file with automatic random filename
@app.route("/files", methods=["POST"])
def create_file_without_name():
    data = request.get_json()

    # Check request data
    if not data or "content" not in data:
        return jsonify({"error": "Missing content"}), 400

    # Generate random filename
    filename = f"{uuid.uuid4().hex}.txt"
    file_path = get_file_path(filename)

    # Save content into new file
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(data["content"])

    return jsonify({
        "message": "File created",
        "filename": filename
    }), 201


# Delete a file
@app.route("/files/<filename>", methods=["DELETE"])
def delete_file(filename):
    file_path = get_file_path(filename)

    # Check if file exists
    if not os.path.exists(file_path):
        return jsonify({"error": "File not found"}), 404

    # Remove file
    os.remove(file_path)

    return jsonify({
        "message": "File deleted",
        "filename": filename
    })


# Update existing file content
@app.route("/files/<filename>", methods=["PUT"])
def update_file(filename):
    file_path = get_file_path(filename)

    # Check if file exists
    if not os.path.exists(file_path):
        return jsonify({"error": "File not found"}), 404

    # Read JSON request data
    data = request.get_json()

    # Validate content
    if not data or "content" not in data:
        return jsonify({"error": "Missing content"}), 400

    # Overwrite file content
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(data["content"])

    return jsonify({
        "message": "File updated",
        "filename": filename
    })


# Start Flask server
if __name__ == "__main__":
    # Create files directory if it doesn't exist
    os.makedirs(FILES_DIR, exist_ok=True)

    # Run app in debug mode
    app.run(debug=True)