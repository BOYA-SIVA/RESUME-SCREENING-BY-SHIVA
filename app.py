import os
import re
from flask import Flask, render_template, request
import PyPDF2
import pytesseract
from PIL import Image

# 🔹 Set Tesseract path (change ONLY if needed)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------- TEXT EXTRACTION ----------
def extract_text_from_pdf(path):
    text = ""
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text()
    return text.lower()

def extract_text_from_image(path):
    try:
        img = Image.open(path).convert("L")
        text = pytesseract.image_to_string(img)
        return text.lower()
    except:
        return ""

# ---------- REQUIRED SKILLS EXTRACTION ----------
def extract_required_skills(job_text):
    """
    Simple rule-based extraction.
    You can expand this list anytime.
    """
    known_skills = [
        "python", "java", "c", "c++", "sql", "full stack",
        "machine learning", "data analysis", "flask",
        "django", "react", "node", "telugu", "english", "hindi"
    ]

    job_text = job_text.lower()
    required = []

    for skill in known_skills:
        if skill in job_text:
            required.append(skill)

    return required

# ---------- RULE-BASED MATCH ----------
def rule_based_match(resume_text, required_skills):
    missing = []

    for skill in required_skills:
        if skill not in resume_text:
            missing.append(skill)

    if len(missing) == 0:
        return 100, []   # ALL CONDITIONS SATISFIED
    else:
        return 0, missing  # FAILED CONDITIONS

# ---------- ROUTES ----------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    resume = request.files["resume"]
    job_desc = request.form["job_description"]

    if resume.filename == "":
        return render_template("index.html", result="No resume uploaded")

    path = os.path.join(UPLOAD_FOLDER, resume.filename)
    resume.save(path)

    if resume.filename.lower().endswith(".pdf"):
        resume_text = extract_text_from_pdf(path)
    elif resume.filename.lower().endswith((".jpg", ".jpeg", ".png")):
        resume_text = extract_text_from_image(path)
    else:
        return render_template("index.html", result="Unsupported file format")

    if resume_text.strip() == "":
        return render_template("index.html", result="Could not extract resume text")

    required_skills = extract_required_skills(job_desc)

    if not required_skills:
        return render_template(
            "index.html",
            result="No recognizable skills found in job description"
        )

    score, missing = rule_based_match(resume_text, required_skills)

    if score == 100:
        result = "✅ MATCH SUCCESSFUL — 100%"
    else:
        result = f"❌ NOT MATCHED — Missing skills: {', '.join(missing)}"

    return render_template(
        "index.html",
        result=result,
        required=required_skills
    )

if __name__ == "__main__":
    app.run(debug=True)
