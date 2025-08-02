from flask import Flask, render_template, request, send_file, jsonify
import os
import json
import subprocess

app = Flask(__name__, template_folder="templates")

@app.route('/')
def index():
    with open("defaulters.json", "r") as f:
        defaulters = json.load(f)
    recordings = [f for f in os.listdir("recordings") if f.endswith(".mp4")]
    transcripts = [f for f in os.listdir("transcripts") if f.endswith(".json")]
    return render_template("index.html", defaulters=defaulters, recordings=recordings, transcripts=transcripts)

@app.route('/call', methods=['POST'])
def call():
    defaulter_id = request.form.get('defaulter_id')
    try:
        result = subprocess.run(
            ["python", "call_defaulter.py", "--defaulter-id", defaulter_id],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            return jsonify({"status": "Call initiated"})
        else:
            return jsonify({"status": "Error", "message": result.stderr}), 500
    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)}), 500

@app.route('/download/recording/<filename>')
def download_recording(filename):
    return send_file(os.path.join("recordings", filename), as_attachment=True)

@app.route('/download/transcript/<filename>')
def download_transcript(filename):
    return send_file(os.path.join("transcripts", filename), as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)