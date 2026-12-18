import os
import json
import urllib.request
import urllib.error

from flask import Blueprint, request, jsonify

creator_bp = Blueprint("creator", __name__)

@creator_bp.route("/creator/generate", methods=["POST", "OPTIONS"])
def generate_creator_content():
    if request.method == "OPTIONS":
        return "", 204

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return jsonify({"error": "Gemini API key missing"}), 503

    data = request.get_json(silent=True) or {}

    topic = str(data.get("topic", "")).strip()
    language = str(data.get("language", "Hindi")).strip()
    video_type = str(data.get("video_type", "YouTube video")).strip()

    if not topic:
        return jsonify({"error": "Video topic is required"}), 400

    if len(topic) > 1500:
        return jsonify({"error": "Topic is too long"}), 413

    prompt = f"""
You are LOST AI YouTube Creator Assistant.

Create a YouTube SEO package for this video.

Topic: {topic}
Language: {language}
Video type: {video_type}

Return ONLY valid JSON with these keys:
title: one attractive, accurate title
description: useful YouTube description
tags: array of 15 relevant tags
hashtags: array of 5 relevant hashtags
script: original short video script
thumbnail_idea: thumbnail concept

Do not promise guaranteed views or subscribers.
Do not use misleading clickbait.
"""

    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        + model + ":generateContent"
    )

    payload = {
        "contents": [
            {"role": "user", "parts": [{"text": prompt}]}
        ],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 1800,
            "responseMimeType": "application/json"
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
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))

        text = result["candidates"][0]["content"]["parts"][0]["text"]
        package = json.loads(text)

        return jsonify({
            "status": "success",
            "creator": package
        })

    except urllib.error.HTTPError as error:
        print("Creator Gemini HTTP error:", error.code)
        return jsonify({"error": "Gemini creator request failed"}), 502

    except Exception as error:
        print("Creator error:", type(error).__name__)
        return jsonify({"error": "Could not generate creator content"}), 502
