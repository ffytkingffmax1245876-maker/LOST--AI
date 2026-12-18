import os
import json
import urllib.request
import urllib.error
from pathlib import Path
from flask import Flask, request, jsonify, send_file
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
from creator_routes import creator_bp
app.register_blueprint(creator_bp)
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
INDEX = Path(__file__).parent / "android/app/src/main/assets/index.html"

@app.after_request
def add_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response

@app.route("/", methods=["GET"])
def home():
    if INDEX.exists():
        return send_file(INDEX)
    return "LOST AI API is running. Open the Android app to use the assistant.", 200

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "online",
        "app": "LOST AI",
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY"))
    })

@app.route("/supabase-config", methods=["GET"])
def supabase_config():
    key = os.getenv("SUPABASE_ANON_KEY", "")
    url = os.getenv("SUPABASE_URL", "")
    if not url or not key.startswith("sb_publishable_"):
        return jsonify({"error": "Supabase public configuration missing"}), 503
    return jsonify({"url": url, "key": key})


@app.route("/chat", methods=["OPTIONS"])
def chat_options():
    return "", 204

@app.route("/chat", methods=["POST"])
def chat():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return jsonify({"error": "Gemini API key is not configured on the server."}), 503

    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({"error": "Message is empty."}), 400
    if len(message) > 4000:
        return jsonify({"error": "Message is too long."}), 413

    # Accept only a small, validated conversation history.
    raw_history = data.get("history", [])
    contents = []

    if isinstance(raw_history, list):
        for item in raw_history[-12:]:
            if not isinstance(item, dict):
                continue

            role = item.get("role")
            text = str(item.get("text", "")).strip()

            if role not in ("user", "model") or not text:
                continue

            contents.append({
                "role": role,
                "parts": [{"text": text[:2000]}]
            })

    # Add the current message after the previous conversation.
    contents.append({
        "role": "user",
        "parts": [{"text": message}]
    })

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

    payload = {
        "systemInstruction": {
            "parts": [{
                "text": (
                    "You are LOST AI, a helpful personal AI assistant. "
                    "Your name is only LOST AI. Never call yourself LISA. "
                    "Use the conversation history to understand context. "
                    "Reply naturally and clearly. Support Hindi, English "
                    "and Assamese. Use the language the user prefers. "
                    "Be friendly, safe and concise."
                )
            }]
        },
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 800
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
        try:
            details = json.loads(error.read().decode("utf-8"))
            error_message = details.get("error", {}).get(
                "message", "Gemini request failed."
            )
        except Exception:
            error_message = "Gemini request failed."

        print("Gemini HTTP error:", error.code, error_message)
        return jsonify({"error": error_message}), 502

    except Exception as error:
        print("Backend error:", type(error).__name__)
        return jsonify({
            "error": "LOST AI server could not reach Gemini."
        }), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
