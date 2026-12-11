# 📚 Smart Research Extractor

A Flask web app that reads a **PDF research paper** or **PPTX presentation** and automatically pulls out the key details, so you don't have to skim the whole document. Built as a CEP mini-project.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-users.db-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/Status-Academic%20Project-4169e1)

![Result page](docs/images/result.png)

---

## ✨ Features

- 🔐 **User registration & login** (SQLite, passwords stored as secure hashes)
- 📄 **Upload PDF or PPTX** files (up to **100 MB**)
- 🔍 **Extracts 7 details:** Author, Software used, Programming language, Title, Problem statement, Algorithm / Methodology, Abstract / Summary
- ✏️ **Editable results**: review and correct every field before exporting
- ⬇️ **Export** as a CSV report, or print / save as PDF from the browser
- 🙅 **No made-up answers**: if something isn't found, it shows `Not found`
- 🗑️ Uploaded files are deleted right after processing

---

## 🖼️ Screenshots

| Login | Register |
|:---:|:---:|
| ![Login](docs/images/login.png) | ![Register](docs/images/register.png) |

| Dashboard | Upload page |
|:---:|:---:|
| ![Dashboard](docs/images/dashboard.png) | ![Upload](docs/images/upload.png) |

| How it works |
|:---:|
| ![How it works](docs/images/how-it-works.png) |

> Screenshots use a small demo PPTX (`Smart Attendance System Using Face Recognition`) and a demo account.

---

## 🔄 How it works

![Workflow](docs/images/workflow.png)

1. Log in or register.
2. Upload a PDF or PPTX file.
3. Text is extracted with **PyMuPDF** (PDF) or **python-pptx** (slides and tables).
4. The text is cleaned, then each field is detected using labelled lines (like `Author: ...`), section headings and keyword lists.
5. You review and edit the results.
6. Download the CSV or print to PDF.

### How each field is detected

![Detection strategies](docs/images/detection-strategies.png)

The chart shows how many detection strategies `app.py` uses per field: a **label pattern** (e.g. `Title: ...`) first, then a **fallback** (section heading, known tool/language list, or first meaningful line). Author has no fallback on purpose, because guessing names is unreliable, so it shows `Not found` instead.

---

## 🛠️ Tech stack

| Part | Technology |
|---|---|
| Backend | Python, Flask |
| PDF reading | PyMuPDF |
| PPTX reading | python-pptx |
| Database | SQLite (`users.db`) |
| Auth | Flask sessions + Werkzeug password hashing |
| Frontend | HTML, CSS, JavaScript (Jinja2 templates) |

---

## 🚀 Setup

**Requirements:** Python 3.10 or newer. Internet is only needed for Google Fonts (the app works without it).

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd smart_research_extractor

# 2. Create a virtual environment
python -m venv venv

# 3. Activate it
venv\Scripts\activate          # Windows (Command Prompt)
# source venv/bin/activate     # macOS / Linux

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the app
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

> The `users.db` file is created automatically on first run.

---

## 🧪 How to test

1. Register a new account, then log in.
2. Upload a text-based PDF research paper or a `.pptx` file.
3. Check the extracted details on the result page and edit if needed.
4. Click **Download CSV report** or **Print / Save as PDF**.

Tip: slides or papers that use labelled lines such as `Title:`, `Author:`, `Software Used:`, `Programming Language:` give the best results.

---

## 📁 Project structure

```text
smart_research_extractor/
├── app.py                  # Flask app, auth, extraction logic
├── requirements.txt
├── README.md
├── users.db                # SQLite user database (auto-created)
├── templates/
│   ├── index.html          # Upload page
│   ├── result.html         # Extracted details
│   ├── dashboard.html      # User dashboard
│   ├── how_it_works.html
│   ├── login.html
│   └── register.html
├── static/
│   ├── style.css
│   └── script.js
└── docs/images/            # Screenshots and graphs used in this README
```

---

## ⚠️ Limitations

- Uses text extraction, headings, regular expressions and keyword matching. It is **not** a full AI model, so unusual wording or layouts can be missed.
- **Scanned PDFs, handwriting and text inside images are not supported** (these need OCR).
- Always verify the results before using them.

## 🔒 Security notes

- Set your own `SECRET_KEY` environment variable before any public deployment. The built-in key is for development only.
- Keep `users.db` private. Consider adding it to `.gitignore` so user accounts are not published on GitHub.
- Turn off `debug=True` in `app.py` when deploying.

## 🔮 Future improvements

1. OCR support for scanned documents
2. Better author detection for common paper layouts
3. DOCX support
4. AI-assisted extraction with a confidence indicator
5. Save previous reports per user (with consent)

---

Made as an academic mini-project. © 2026 Smart Research Extractor
