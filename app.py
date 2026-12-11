from flask import Flask, render_template, request, send_file, flash, redirect, url_for, session
from werkzeug.utils import secure_filename
from pathlib import Path
import pymupdf
from pptx import Presentation
import re
import io
import csv
from datetime import datetime
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-this-secret-key")
DATABASE = Path("users.db")

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with get_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")

init_db()
UPLOAD_FOLDER = Path("uploads")
UPLOAD_FOLDER.mkdir(exist_ok=True)
ALLOWED_EXTENSIONS = {"pdf", "pptx"}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100 MB
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_pdf_text(path):
    doc = pymupdf.open(path)
    return "\n".join(page.get_text("text") for page in doc)

def extract_pptx_text(path):
    presentation = Presentation(path)
    chunks = []
    for slide_no, slide in enumerate(presentation.slides, start=1):
        chunks.append(f"Slide {slide_no}")
        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False):
                value = shape.text.strip()
                if value:
                    chunks.append(value)
            if getattr(shape, "has_table", False):
                for row in shape.table.rows:
                    chunks.append(" | ".join(cell.text.strip() for cell in row.cells))
    return "\n".join(chunks)

def clean_text(text):
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def find_first(patterns, text, flags=re.IGNORECASE | re.MULTILINE):
    for pattern in patterns:
        match = re.search(pattern, text, flags)
        if match:
            return match.group(1).strip(" \t:.-\n")
    return "Not found"

def extract_details(text, filename):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    first_lines = lines[:18]

    title = find_first([
        r"^\s*Title\s*[:\-]\s*(.+)$",
        r"^\s*Title\s+(.+)$"
    ], text)
    if title == "Not found":
        # A practical fallback: first substantial non-generic line.
        ignored = {"abstract", "introduction", "contents", "table of contents"}
        for line in first_lines:
            candidate = re.sub(r"\s+", " ", line).strip()
            if len(candidate) >= 8 and candidate.lower() not in ignored and not candidate.lower().startswith("slide "):
                title = candidate[:180]
                break

    author = find_first([
        r"^\s*(?:Author(?:s)?(?: Name)?|By)\s*[:\-]\s*(.+)$",
        r"^\s*Authors?\s+(.+)$"
    ], text)
    if author == "Not found":
        # Search a short area near title for likely author names, but do not guess.
        author = "Not found"

    software = find_first([
        r"^\s*(?:Software Used|Tools Used|Software|Tools)\s*[:\-]\s*(.+)$"
    ], text)
    if software == "Not found":
        known_tools = ["Visual Studio Code", "VS Code", "PyCharm", "Jupyter Notebook",
                       "MATLAB", "Android Studio", "Eclipse", "Google Colab",
                       "Microsoft PowerPoint", "TensorFlow", "PyTorch"]
        found = [tool for tool in known_tools if re.search(re.escape(tool), text, re.I)]
        if found:
            software = ", ".join(dict.fromkeys(found))

    language = find_first([
        r"^\s*(?:Programming Language|Language|Languages)\s*[:\-]\s*(.+)$"
    ], text)
    if language == "Not found":
        known_languages = ["Python", "C++", "C#", "JavaScript", "Java", "C", "PHP", "R"]
        found = [lang for lang in known_languages
                 if re.search(r"(?<![A-Za-z0-9+#])" + re.escape(lang) + r"(?![A-Za-z0-9+#])", text, re.I)]
        if found:
            language = ", ".join(dict.fromkeys(found))

    problem = find_first([
        r"^\s*(?:Problem Statement|Problem Definition|Research Problem)\s*[:\-]\s*(.+)$",
        r"^\s*(?:Problem Statement|Problem Definition|Research Problem)\s*$\n(.+?)(?=\n[A-Z][^\n]{2,40}\n|$)"
    ], text)
    if problem == "Not found":
        problem = find_section(text, ["problem statement", "problem definition", "research problem"])

    algorithm = find_first([
        r"^\s*(?:Algorithm|Proposed Algorithm|Methodology|Method)\s*[:\-]\s*(.+)$"
    ], text)
    if algorithm == "Not found":
        algorithm = find_section(text, ["algorithm", "methodology", "proposed method"])

    abstract = find_section(text, ["abstract", "summary"])
    return {
        "source_file": filename,
        "author": author,
        "software": software,
        "language": language,
        "title": title,
        "problem": problem,
        "algorithm": algorithm,
        "abstract": abstract,
        "full_text": text
    }

def find_section(text, headings):
    lines = [line.strip() for line in text.splitlines()]
    for i, line in enumerate(lines):
        normalized = re.sub(r"[^a-z ]", "", line.lower()).strip()
        if normalized in headings:
            collected = []
            for next_line in lines[i + 1:]:
                item = next_line.strip()
                if not item:
                    if collected:
                        break
                    continue
                if len(item) < 65 and (item.isupper() or re.match(r"^\d+[\.)]?\s+[A-Z]", item)):
                    break
                collected.append(item)
                if len(" ".join(collected)) > 900:
                    break
            if collected:
                return " ".join(collected)
    return "Not found"

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(username) < 3:
            flash("Username must contain at least 3 characters.", "error")
        elif "@" not in email or "." not in email:
            flash("Please enter a valid email address.", "error")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
        elif password != confirm_password:
            flash("Passwords do not match.", "error")
        else:
            try:
                with get_db() as db:
                    cursor = db.execute(
                        "INSERT INTO users (username, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
                        (username, email, generate_password_hash(password), datetime.now().isoformat(timespec="seconds"))
                    )
                    session.clear()
                    session["user_id"] = cursor.lastrowid
                    session["username"] = username
                flash("Account created successfully. Welcome!", "success")
                return redirect(url_for("index"))
            except sqlite3.IntegrityError:
                flash("That username or email is already registered. Please log in or use another one.", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash("You are now logged in.", "success")
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "error")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if not session.get("user_id"):
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    return render_template("dashboard.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))

@app.route("/", methods=["GET", "POST"])
def index():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    if request.method == "POST":
        uploaded = request.files.get("document")
        if not uploaded or not uploaded.filename:
            flash("Please choose a PDF or PPTX file.", "error")
            return redirect(url_for("index"))
        if not allowed_file(uploaded.filename):
            flash("Unsupported format. Please upload a PDF or PPTX file.", "error")
            return redirect(url_for("index"))

        safe_name = secure_filename(uploaded.filename)
        unique_name = f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{safe_name}"
        path = UPLOAD_FOLDER / unique_name
        uploaded.save(path)
        try:
            if path.suffix.lower() == ".pdf":
                raw_text = extract_pdf_text(path)
            else:
                raw_text = extract_pptx_text(path)
            raw_text = clean_text(raw_text)
            if not raw_text:
                flash("No readable text was found. Scanned PDFs need OCR before they can be processed.", "error")
                return redirect(url_for("index"))
            details = extract_details(raw_text, safe_name)
            return render_template("result.html", details=details)
        except Exception as exc:
            flash(f"Could not read this file. Please check that it is a valid PDF or PPTX. ({exc})", "error")
            return redirect(url_for("index"))
        finally:
            # Keep uploads temporary only during processing.
            try:
                path.unlink(missing_ok=True)
            except Exception:
                pass
    return render_template("index.html")

@app.route("/how-it-works")
def how_it_works():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    return render_template("how_it_works.html")

@app.route("/download-csv", methods=["POST"])
def download_csv():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    fields = ["source_file", "author", "software", "language", "title", "problem", "algorithm", "abstract"]
    fields = ["source_file", "author", "software", "language", "title", "problem", "algorithm", "abstract"]
    values = {field: request.form.get(field, "Not found") for field in fields}
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Field", "Extracted Information"])
    for field in fields:
        writer.writerow([field.replace("_", " ").title(), values[field]])
    memory = io.BytesIO(output.getvalue().encode("utf-8-sig"))
    memory.seek(0)
    return send_file(memory, mimetype="text/csv", as_attachment=True, download_name="extracted_research_details.csv")

if __name__ == "__main__":
    app.run(debug=True)
