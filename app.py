from flask import Flask, request, jsonify, render_template, send_file
import requests
import os

from reportlab.platypus import SimpleDocTemplate, Preformatted
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

app = Flask(__name__)

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "No input received"}), 400

        prompt = f"""
Generate a clean, well-structured curriculum.

Skill: {data['skill']}
Level: {data['level']}
Semesters: {data['semesters']}
Weekly Hours: {data['hours']}
Industry Focus: {data['industry']}

Format clearly with headings for semesters and courses.
Do not include explanations.
"""

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": "llama3:latest",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": 600,
                    "temperature": 0.5
                }
            },
            timeout=600
        )

        result = response.json().get("response", "")

        return jsonify({"curriculum": result})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


from io import BytesIO

@app.route("/download", methods=["POST"])
def download_pdf():
    try:
        data = request.get_json()
        content = data.get("content", "")

        buffer = BytesIO()

        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        formatted = Preformatted(content, styles["Normal"])
        elements.append(formatted)

        doc.build(elements)

        buffer.seek(0)

        return send_file(buffer, as_attachment=True,
                         download_name="curriculum.pdf",
                         mimetype="application/pdf")

    except Exception as e:
        return jsonify({"error": str(e)}), 500



if __name__ == "__main__":
    app.run(debug=True, port=5000)
