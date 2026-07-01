from flask import Flask, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv
from groq import Groq

import os
import json
import uuid
import statistics
from datetime import datetime

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

app = Flask(__name__)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[],
    storage_uri="memory://",
)

LOG_FILE = "audit_log.json"

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w") as f:
        json.dump([], f)


def load_log():
    with open(LOG_FILE, "r") as f:
        return json.load(f)


def save_log(data):
    with open(LOG_FILE, "w") as f:
        json.dump(data, f, indent=4)


def stylometric_score(text):
    sentences = [s for s in text.replace("!", ".").replace("?", ".").split(".") if s.strip()]
    words = text.split()

    if len(words) == 0:
        return 0.5

    sentence_lengths = [len(s.split()) for s in sentences] if sentences else [len(words)]

    variance = statistics.pstdev(sentence_lengths) if len(sentence_lengths) > 1 else 0

    unique_ratio = len(set(words)) / len(words)

    punctuation = sum(text.count(c) for c in ",;:!?")

    score = (
        (1 - min(variance / 20, 1)) * 0.4 +
        (1 - unique_ratio) * 0.4 +
        min(punctuation / 20, 1) * 0.2
    )

    return round(min(max(score, 0), 1), 2)


def get_groq_score(text):

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0,
            max_completion_tokens=5,
            messages=[
                {
                    "role": "system",
                    "content": "Reply ONLY with a decimal number between 0 and 1. Example: 0.82"
                },
                {
                    "role": "user",
                    "content": text
                }
            ]
        )

        result = response.choices[0].message.content.strip()

        try:
            score = float(result)
        except:
            score = 0.5

        return score

    except Exception as e:
        print(e)
        return 0.5


def confidence_score(llm_score, style_score):
    return round((llm_score + style_score) / 2, 2)


def get_label(score):
    if score >= 0.80:
        return "This content is likely AI-generated with high confidence."
    elif score >= 0.40:
        return "The system cannot confidently determine whether this content is AI-generated or human-written."
    else:
        return "This content appears to be human-written with high confidence."
    


@app.route("/submit", methods=["POST"])
@limiter.limit("10 per minute;100 per day")
def submit():

    data = request.get_json()

    text = data.get("text", "")
    creator = data.get("creator_id", "")

    llm = get_groq_score(text)
    style = stylometric_score(text)

    confidence = confidence_score(llm, style)

    label = get_label(confidence)

    content_id = str(uuid.uuid4())

    entry = {
        "content_id": content_id,
        "creator_id": creator,
        "timestamp": datetime.utcnow().isoformat(),
        "llm_score": llm,
        "style_score": style,
        "confidence": confidence,
        "label": label,
        "status": "classified"
    }

    log = load_log()
    log.append(entry)
    save_log(log)

    return jsonify(entry)


@app.route("/appeal", methods=["POST"])
def appeal():

    data = request.get_json()

    content_id = data.get("content_id")
    reasoning = data.get("creator_reasoning")

    log = load_log()

    for entry in log:
        if entry["content_id"] == content_id:
            entry["status"] = "under_review"
            entry["appeal_reasoning"] = reasoning
            break

    save_log(log)

    return jsonify({
        "message": "Appeal received.",
        "content_id": content_id,
        "status": "under_review"
    })


@app.route("/log", methods=["GET"])
def get_log():

    return jsonify({
        "entries": load_log()
    })


@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "message": "Provenance Guard API Running"
    })


if __name__ == "__main__":
    app.run(debug=True)