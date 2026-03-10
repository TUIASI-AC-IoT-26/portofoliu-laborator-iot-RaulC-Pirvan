import io
from flask import Flask, send_file
import os.path

BINARY_NAME = "sample_project.bin"

app = Flask(__name__)

@app.route('/firmware.bin')
def firm():
    with open("build\\"+BINARY_NAME, 'rb') as bites:
        print(bites)
        return send_file(
                     io.BytesIO(bites.read()),
                     mimetype='application/octet-stream'
               )

@app.route("/")
def hello():
    return "Hello World!"

@app.route("/version")
def getVersion():
    try:
        with open('versioning', 'r') as file:
            return file.readline().strip()
    except FileNotFoundError:
        return "version file missing", 404
if __name__ == '__main__':
    app.run(host='0.0.0.0', ssl_context=('ca_cert.pem', 'ca_key.pem'), debug=True)