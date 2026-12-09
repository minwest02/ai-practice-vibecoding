# Created: 2026-12-09 19:08 (KST)
# Last modified: 2026-12-09 19:20 (KST)
"""
Handwritten Digit Recognition - Web version (Flask).

Run:  python app.py   ->  open http://localhost:5000
The browser sends the drawing as a PNG data URL to /predict,
and the server answers with the recognized digit and probabilities.
"""
import base64
import io
import os
import sys
import threading
import webbrowser

from flask import Flask, jsonify, render_template, request
from PIL import Image

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import digit_model  # noqa: E402

PORT = int(os.environ.get("PORT", 5000))

app = Flask(__name__)
bundle = digit_model.load_or_train()


@app.route("/")
def index():
    return render_template("index.html", dataset=bundle["dataset"], accuracy=bundle["accuracy"] * 100)


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True) or {}
    data_url = data.get("image", "")
    if "," not in data_url:
        return jsonify({"error": "No image received."}), 400
    try:
        raw = base64.b64decode(data_url.split(",", 1)[1])
        image = Image.open(io.BytesIO(raw)).convert("RGBA")
        # Transparent pixels become white so the background is uniform.
        background = Image.new("RGBA", image.size, (255, 255, 255, 255))
        image = Image.alpha_composite(background, image).convert("L")
    except Exception:
        return jsonify({"error": "Invalid image."}), 400

    output = digit_model.predict(bundle, image)
    if output is None:
        return jsonify({"error": "Please draw a digit first."}), 400
    digit, confidence, probs = output
    return jsonify({"digit": digit, "confidence": confidence, "probabilities": probs})


if __name__ == "__main__":
    url = f"http://localhost:{PORT}"
    print(f"Web server running at {url}  (press Ctrl+C to stop)")
    if os.environ.get("NO_BROWSER") != "1":
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=PORT, debug=False)
