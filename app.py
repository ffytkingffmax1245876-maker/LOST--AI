import os
import json
import urllib.request
import urllib.error

from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


@app.after_request
def add_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "online",
        "app": "LOST AI"
    })


@app.route("/chat", methods=["OPTIONS"])
def chat_options():
    return "", 204


@app.route("/chat", methods=["POST"])
def chat():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return jsonify({
            "error": "Gemini API key is not configured on the server."
        }), 503

    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({"error": "Message is empty."}), 400

    if len(message) > 4000:
        return jsonify({"error": "Message is too long."}), 413

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"models/{MODEL}:generateContent"
    )

    payload = {
        "systemInstruction": {
            "parts": [{
                "text": (
                    "You are LOST AI, a helpful assistant. "
                    "Reply naturally and clearly. "
                    "Support Hindi, English and Assamese. "
                    "Use the language the user prefers."
                )
            }]
        },
        "contents": [{
            "role": "user",
            "parts": [{"text": message}]
        }],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 700
        }
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            result = json.loads(response.read().decode("utf-8"))

        answer = (
            result.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text", "")
        )

        if not answer:
            return jsonify({"error": "No answer received from Gemini."}), 502

        return jsonify({"reply": answer})

    except urllib.error.HTTPError as error:
        # Do not expose API keys or request headers.
        try:
            details = json.loads(error.read().decode("utf-8"))
            message = details.get("error", {}).get("message", "Gemini request failed.")
        except Exception:
            message = "Gemini request failed."

        print("Gemini HTTP error:", error.code, message)
        return jsonify({"error": message}), 502

    except Exception as error:
        print("Backend error:", type(error).__name__)
        return jsonify({
            "error": "LOST AI server could not reach Gemini."
        }), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
