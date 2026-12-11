# Smart Research Extractor

A beginner-friendly CEP mini-project website. Upload a PDF research paper or PPTX presentation and extract:
- Author name
- Software used
- Programming language
- Title
- Problem statement
- Algorithm / methodology
- Abstract / summary

## Requirements
- Python 3.10 or newer
- Internet connection for the Google Fonts used in the design (the app itself works without it)

## Setup on Windows

1. Extract this ZIP file.
2. Open the extracted `smart_research_extractor` folder in VS Code.
3. Open Terminal in VS Code.
4. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

5. Activate it in Command Prompt:

   ```bat
   venv\Scripts\activate
   ```

   If you use PowerShell and activation is blocked, open Command Prompt in VS Code instead.

6. Install the required libraries:

   ```bash
   pip install -r requirements.txt
   ```

7. Start the website:

   ```bash
   python app.py
   ```

8. Open this address in Chrome:

   `http://127.0.0.1:5000`

## How to test
- Upload a text-based PDF research paper or a `.pptx` presentation.
- The result page displays extracted details in editable boxes.
- Click **Download CSV report** to save the reviewed details.
- Use **Print / Save as PDF** to save a PDF copy from the browser.

## Important limitations
This first version uses text extraction, headings, regular expressions and keyword matching. It is not a full AI model, so it may miss information when a document uses unusual wording or formatting. It does not read text inside images, handwritten notes, or scanned PDF pages. Those need OCR. It deliberately shows `Not found` rather than making up missing facts.

## Project structure

```text
smart_research_extractor/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   ├── index.html
│   └── result.html
└── static/
    ├── style.css
    └── script.js
```

## Suggested future improvements
1. Add OCR for scanned documents.
2. Improve author detection for common research-paper layouts.
3. Add DOCX support.
4. Add AI-assisted extraction and a confidence indicator.
5. Save previous reports in a database (with user consent).


## Login and registration
The app now includes optional user registration and login. Accounts are stored in a local SQLite database (`users.db`) and passwords are stored as secure password hashes. Uploading and viewing the existing pages remain available without login in this first stage. Keep `users.db` private and do not use the development secret key for a public deployment.
