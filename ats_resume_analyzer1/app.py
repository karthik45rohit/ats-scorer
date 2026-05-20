from flask import Flask, render_template, request, flash, redirect
import os
import sqlite3

from resume_parser.parser import parse_resume, is_resume
from matcher.match_engine import match_score

app = Flask(__name__)
app.secret_key = "super_secret_key" # Required for flash messages

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "docx"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def init_db():
    conn = sqlite3.connect('resumes.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            job_desc TEXT NOT NULL,
            match_score REAL NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Initialize DB on startup
init_db()

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/", methods=["GET","POST"])
def index():
    result = None

    if request.method == "POST":
        if "resume" not in request.files:
            flash("No file part")
            return redirect(request.url)
            
        resume = request.files["resume"]
        match_mode = request.form.get("match_mode", "domain")
        
        job_desc = ""
        selected_domain = "General Software Engineering"
        
        if match_mode == "description":
            job_desc = request.form.get("job_desc", "")
            if not job_desc.strip():
                flash("Job description cannot be empty in Job Description mode.")
                return redirect(request.url)
        else:
            selected_domain = request.form.get("job_domain", "General Software Engineering")
        
        if resume.filename == "":
            flash("No selected file")
            return redirect(request.url)
            
        if not allowed_file(resume.filename):
            flash("Invalid file type. Only PDF and DOCX are allowed.")
            return redirect(request.url)

        try:
            path = os.path.join(app.config["UPLOAD_FOLDER"], resume.filename)
            resume.save(path)

            # Get full text and sections
            parsed_data = parse_resume(path)
            resume_text = parsed_data["full_text"]

            # Validate that the uploaded file is actually a resume
            valid, reason = is_resume(resume_text)
            if not valid:
                flash(f"⚠️ Invalid document: {reason}")
                return redirect(request.url)

            # Calculate match score and get keyword breakdown
            result = match_score(resume_text, job_desc, selected_domain, match_mode)
            
            # Store in DB
            try:
                conn = sqlite3.connect('resumes.db')
                c = conn.cursor()
                # Assuming match_score returns a dict with 'score', adjust if it just returns a number
                score_val = result.get('score', 0) if isinstance(result, dict) else result
                
                # store the domain name if description is empty so DB constraint doesn't fail
                db_job_desc = job_desc if match_mode == "description" else f"Domain Match: {selected_domain}"
                
                c.execute(
                    "INSERT INTO scans (filename, job_desc, match_score) VALUES (?, ?, ?)",
                    (resume.filename, db_job_desc, score_val)
                )
                conn.commit()
            except sqlite3.Error as db_e:
                print(f"Database error: {db_e}")
            finally:
                if 'conn' in locals():
                    conn.close()
            
        except Exception as e:
            flash(f"An error occurred while processing: {str(e)}")
            return redirect(request.url)

    return render_template("index.html", result=result)

if __name__ == "__main__":
    app.run(debug=True)