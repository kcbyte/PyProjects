import json
import uuid
from datetime import date
from flask import Flask, render_template, request, jsonify
import webview

DATA_FILE = "data.json"

app = Flask(__name__)

def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"projects": []}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/projects", methods=["GET"])
def get_projects():
    return jsonify(load_data())

@app.route("/api/projects", methods=["POST"])
def create_project():
    data = load_data()
    payload = request.json

    project = {
        "id": str(uuid.uuid4()),
        "name": payload["name"],
        "total_points": payload["total_points"],
        "points_unit": payload["unit"],
        "timeframe_days": payload["timeframe_days"],
        "progress_points": 0,
        "history": []
    }

    data["projects"].append(project)
    save_data(data)
    return jsonify(project)

@app.route("/api/projects/<pid>/add_point", methods=["POST"])
def add_point(pid):
    data = load_data()
    payload = request.json
    today = payload.get("date", str(date.today()))

    for p in data["projects"]:
        if p["id"] == pid:
            p["progress_points"] += payload["points"]
            p["history"].append({
                "date": today,
                "points": payload["points"]
            })
            break

    save_data(data)
    return jsonify({"status": "ok"})

def start():
    webview.create_window(
        "Project Completion Tracker",
        app,
        width=1200,
        height=800
    )
    webview.start()

if __name__ == "__main__":
    start()