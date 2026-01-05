import os
import random
import numpy as np
from flask import Flask, request, jsonify, send_from_directory
import matplotlib.pyplot as plt
from PIL import Image

from google import genai
from google.genai import types

# Import your existing modules
from LinearRegression import load_data, train_data  # from your files

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PLOTS_DIR = os.path.join(BASE_DIR, "static", "plots")
os.makedirs(PLOTS_DIR, exist_ok=True)

# -------------------------
# Load Data + Train Model
# -------------------------

DATA_PATH = os.path.join(BASE_DIR, "PulseBatDataset(2).xlsx")  # adjust if needed

data, headers = load_data(DATA_PATH)
X = data[:, :-1]  # voltages U1–U21
y = data[:, -1]   # SOH

model, (X_train, X_test, y_train, y_test) = train_data(X, y)

# -------------------------
# Gemini setup
# -------------------------

GEMINI_API_KEY = "AIzaSyD0L9LZdYJ9u6UTR-U8sF2htzQASZijo-o"
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None
AI_MODEL = "gemini-2.5-flash"

SYSTEM_INSTRUCTIONS = """
You are a Battery Pack SOH Assistant.
You analyze 21-cell Li-ion battery data using linear regression predictions.
Explain SOH, weak cells, and pack health in simple engineering terms.
"""


# -------------------------
# Serve index.html directly
# -------------------------

@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


# -------------------------
# Helper: Generate plot
# -------------------------

def generate_voltage_plot(voltages, predicted_soh, threshold):
    plt.figure(figsize=(8, 5))
    cell_nums = np.arange(1, 22)

    bars = plt.bar(cell_nums, voltages)

    avg_voltage = np.mean(voltages)
    plt.axhline(y=avg_voltage, color="red", linestyle="--",
                label=f"Avg = {avg_voltage:.3f} V")

    plt.title(f"Cell Voltages (U1–U21)\nPredicted SOH = {predicted_soh:.4f}")
    plt.xlabel("Cell Number")
    plt.ylabel("Voltage Response")
    plt.legend()

    # Highlight low weak cells
    for bar, v in zip(bars, voltages):
        if v < avg_voltage * 0.95:
            bar.set_color("orange")

    filename = f"plot_{random.randint(100000, 999999)}.png"
    filepath = os.path.join(PLOTS_DIR, filename)

    plt.tight_layout()
    plt.savefig(filepath)
    plt.close()

    return filename, filepath


# -------------------------
# Helper: Gemini reply
# -------------------------

def gemini_reply(prompt, image_path=None):
    if client is None:
        return "Gemini API key not configured."

    contents = [prompt]

    if image_path:
        img = Image.open(image_path)
        contents.append(img)

    response = client.models.generate_content(
        model=AI_MODEL,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTIONS),
        contents=contents
    )

    return response.text


# -------------------------
# API: General Chat
# -------------------------

@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(force=True)
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"reply": "Please type something first."})

    reply = gemini_reply(message)
    return jsonify({"reply": reply})


# -------------------------
# API: Run Random SOH Check
# -------------------------

SOH_THRESHOLD = 0.60  # default

@app.route("/api/check", methods=["POST"])
def api_check():
    global SOH_THRESHOLD

    # Pick a random sample from test set
    idx = random.randint(0, len(X_test) - 1)
    voltages = X_test[idx]
    actual_soh = y_test[idx]
    pred_soh = float(model.predict(voltages.reshape(1, -1))[0])

    # Generate voltage plot image
    filename, full_path = generate_voltage_plot(voltages, pred_soh, SOH_THRESHOLD)

    prompt = f"""
Analyze this battery pack voltage profile.

Predicted SOH: {pred_soh:.4f}
Actual SOH: {actual_soh:.4f}
Threshold: {SOH_THRESHOLD:.2f}

Explain if the pack is healthy, unhealthy, and which cells look weak.
"""

    reply = gemini_reply(prompt, image_path=full_path)

    return jsonify({
        "reply": reply,
        "image_url": f"/static/plots/{filename}"
    })


# -------------------------
# API: Update Threshold
# -------------------------

@app.route("/api/threshold", methods=["POST"])
def update_threshold():
    global SOH_THRESHOLD
    data = request.get_json(force=True)

    try:
        value = float(data.get("threshold"))
        if 0 < value <= 1:
            SOH_THRESHOLD = value
            return jsonify({"ok": True, "threshold": value})
        else:
            return jsonify({"ok": False, "error": "Threshold must be between 0 and 1"}), 400
    except:
        return jsonify({"ok": False, "error": "Invalid value"}), 400


# -------------------------
# Serve static plot images
# -------------------------

@app.route("/static/plots/<path:filename>")
def serve_plot(filename):
    return send_from_directory(PLOTS_DIR, filename)


# -------------------------
# Run server
# -------------------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
