from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)
DATA_FILE = "data.json"


# -----------------------------
# Load & Save Data
# -----------------------------
def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


# -----------------------------
# PHQ-9 Mental Health Score
# -----------------------------
def calculate_phq9_score(answers):
    score = sum(answers)

    if score <= 4:
        level = "Minimal"
    elif score <= 9:
        level = "Mild"
    elif score <= 14:
        level = "Moderate"
    elif score <= 19:
        level = "Moderately Severe"
    else:
        level = "Severe"

    return score, level


# -----------------------------
# Register Patient
# -----------------------------
@app.route("/register", methods=["POST"])
def register_patient():
    data = load_data()

    patient_id = request.json.get("id")
    name = request.json.get("name")
    age = request.json.get("age")

    if patient_id in data:
        return jsonify({"error": "Patient already exists"}), 400

    data[patient_id] = {
        "name": name,
        "age": age,
        "visits": []
    }

    save_data(data)
    return jsonify({"message": "Patient registered"})


# -----------------------------
# Record Visit
# -----------------------------
@app.route("/visit", methods=["POST"])
def record_visit():
    data = load_data()

    patient_id = request.json.get("id")

    if patient_id not in data:
        return jsonify({"error": "Patient not found"}), 404

    symptoms = request.json.get("symptoms")
    diagnosis = request.json.get("diagnosis")
    medication = request.json.get("medication")

    visit = {
        "symptoms": symptoms,
        "diagnosis": diagnosis,
        "medication": medication
    }

    # Optional PHQ-9
    phq9_answers = request.json.get("phq9")

    if phq9_answers:
        score, level = calculate_phq9_score(phq9_answers)
        visit["phq9_score"] = score
        visit["mental_state"] = level

    data[patient_id]["visits"].append(visit)

    save_data(data)
    return jsonify({"message": "Visit recorded"})


# -----------------------------
# View Patient
# -----------------------------
@app.route("/patient/<patient_id>", methods=["GET"])
def view_patient(patient_id):
    data = load_data()

    if patient_id not in data:
        return jsonify({"error": "Not found"}), 404

    return jsonify(data[patient_id])


# -----------------------------
# Search Patient
# -----------------------------
@app.route("/search", methods=["GET"])
def search_patient():
    data = load_data()
    name_query = request.args.get("name", "").lower()

    results = []

    for pid, patient in data.items():
        if name_query in patient["name"].lower():
            results.append({
                "id": pid,
                "name": patient["name"],
                "age": patient["age"]
            })

    return jsonify(results)


# -----------------------------
# Run Server
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)