from flask import Flask, render_template, request
import PyPDF2
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

skills_list = [
    "python", "java", "c++", "machine learning", "ai",
    "data analysis", "sql", "html", "css", "javascript",
    "deep learning", "nlp", "pandas", "numpy"
]


# 🔥 UPDATED: file_path हटाकर direct file पढ़ेंगे
def extract_text(file):
    text = ""
    try:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text()
    except:
        return ""
    return text


def calculate_similarity(resume, job_desc):
    try:
        texts = [resume, job_desc]
        tfidf = TfidfVectorizer()
        tfidf_matrix = tfidf.fit_transform(texts)
        score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
        return round(score[0][0] * 100, 2)
    except:
        return 0


def extract_skills(text):
    found_skills = []
    text = text.lower()
    for skill in skills_list:
        if skill in text:
            found_skills.append(skill)
    return found_skills


def get_missing_skills(resume_skills, job_skills):
    resume_set = set([s.lower() for s in resume_skills])
    return [skill for skill in job_skills if skill.lower() not in resume_set]


def get_suggestions(missing_skills):
    suggestions = []
    if missing_skills:
        suggestions.append("Add missing skills to your resume")
    if "machine learning" in missing_skills:
        suggestions.append("Try adding Machine Learning projects")
    if "java" in missing_skills:
        suggestions.append("Consider learning Java basics")
    if "sql" in missing_skills:
        suggestions.append("Improve SQL knowledge")
    if "python" in missing_skills:
        suggestions.append("Learn Python fundamentals")
    return suggestions


@app.route("/", methods=["GET", "POST"])
def index():
    score = None
    resume_skills = []
    job_skills = []
    missing_skills = []
    suggestions = []
    error = None

    try:
        if request.method == "POST":
            file = request.files.get("resume")
            job_desc = request.form.get("job_desc") or ""

            if not file or file.filename == "":
                error = "Please upload resume ❌"

            elif not job_desc.strip():
                error = "Please enter job description ❌"

            else:
                # 🔥 FINAL FIX: file save हटाया
                resume_text = extract_text(file)

                if not resume_text.strip():
                    error = "Resume not readable ❌"
                else:
                    score = calculate_similarity(resume_text, job_desc)
                    resume_skills = extract_skills(resume_text)
                    job_skills = extract_skills(job_desc)
                    missing_skills = get_missing_skills(resume_skills, job_skills)
                    suggestions = get_suggestions(missing_skills)

    except Exception as e:
        error = f"Error: {str(e)}"

    return render_template(
        "index.html",
        score=score,
        resume_skills=resume_skills,
        job_skills=job_skills,
        missing_skills=missing_skills,
        suggestions=suggestions,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)