from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_connection
from skill_extractor import extract_skills_from_text, save_skills
from insert_jobs import insert_job
from datetime import datetime, timezone
import uuid

app = Flask(__name__)
app.secret_key = "job-search-agent-secret"


def query(sql, params=()):
    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def query_one(sql, params=()):
    with get_connection() as conn:
        row = conn.execute(sql, params).fetchone()
    return dict(row) if row else None


# ── Dashboard ──────────────────────────────────────────────────────────────────
@app.route("/")
def dashboard():
    total_jobs = query_one("SELECT COUNT(*) AS n FROM jobs")["n"]
    total_skills = query_one("SELECT COUNT(DISTINCT skill) AS n FROM skills")["n"]
    total_companies = query_one("SELECT COUNT(DISTINCT company) AS n FROM jobs")["n"]
    recent_jobs = query(
        "SELECT * FROM jobs ORDER BY collected_at DESC LIMIT 5"
    )
    top_skills = query(
        "SELECT skill, COUNT(*) AS cnt FROM skills GROUP BY skill ORDER BY cnt DESC LIMIT 10"
    )
    return render_template(
        "index.html",
        total_jobs=total_jobs,
        total_skills=total_skills,
        total_companies=total_companies,
        recent_jobs=recent_jobs,
        top_skills=top_skills,
    )


# ── Jobs list ──────────────────────────────────────────────────────────────────
@app.route("/jobs")
def jobs():
    search = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    sort = request.args.get("sort", "date")

    sql = "SELECT * FROM jobs WHERE 1=1"
    params = []

    if search:
        sql += " AND (title LIKE ? OR company LIKE ? OR description LIKE ?)"
        params += [f"%{search}%", f"%{search}%", f"%{search}%"]
    if location:
        sql += " AND location LIKE ?"
        params.append(f"%{location}%")

    if sort == "salary":
        sql += " ORDER BY salary_max DESC NULLS LAST"
    elif sort == "company":
        sql += " ORDER BY company ASC"
    else:
        sql += " ORDER BY date_posted DESC"

    jobs_list = query(sql, params)
    locations = [r["location"] for r in query("SELECT DISTINCT location FROM jobs ORDER BY location")]
    return render_template("jobs.html", jobs=jobs_list, search=search,
                           location=location, sort=sort, locations=locations)


# ── Job detail ─────────────────────────────────────────────────────────────────
@app.route("/job/<job_id>")
def job_detail(job_id):
    job = query_one("SELECT * FROM jobs WHERE job_id = ?", (job_id,))
    if not job:
        flash("Job not found.", "danger")
        return redirect(url_for("jobs"))
    skills = query("SELECT skill, confidence FROM skills WHERE job_id = ? ORDER BY skill", (job_id,))
    return render_template("job_detail.html", job=job, skills=skills)


# ── Skills analytics ───────────────────────────────────────────────────────────
@app.route("/skills")
def skills():
    all_skills = query(
        "SELECT skill, COUNT(*) AS cnt FROM skills GROUP BY skill ORDER BY cnt DESC"
    )
    return render_template("skills.html", skills=all_skills)


# ── Add job ────────────────────────────────────────────────────────────────────
@app.route("/add-job", methods=["GET", "POST"])
def add_job():
    if request.method == "POST":
        f = request.form
        job = {
            "job_id":        f.get("job_id") or f"manual_{uuid.uuid4().hex[:8]}",
            "source":        "manual",
            "title":         f.get("title"),
            "company":       f.get("company"),
            "location":      f.get("location"),
            "salary_min":    float(f["salary_min"]) if f.get("salary_min") else None,
            "salary_max":    float(f["salary_max"]) if f.get("salary_max") else None,
            "currency":      f.get("currency", "GBP"),
            "contract_time": f.get("contract_time"),
            "contract_type": f.get("contract_type"),
            "category":      f.get("category"),
            "description":   f.get("description"),
            "url":           f.get("url"),
            "date_posted":   f.get("date_posted") or str(datetime.now(timezone.utc).date()),
            "collected_at":  datetime.now(timezone.utc).isoformat(),
        }
        if insert_job(job):
            skills = extract_skills_from_text(job["description"])
            save_skills(job["job_id"], skills)
            flash(f"Job added with {len(skills)} skills extracted.", "success")
        else:
            flash("A job with that ID already exists.", "warning")
        return redirect(url_for("jobs"))
    return render_template("add_job.html")


# ── Bulk actions ───────────────────────────────────────────────────────────────
@app.route("/extract", methods=["POST"])
def extract():
    from skill_extractor import run_extraction
    run_extraction()
    flash("Skill extraction complete.", "success")
    return redirect(url_for("skills"))


@app.route("/load-samples", methods=["POST"])
def load_samples():
    from sample_data import SAMPLE_JOBS
    from insert_jobs import insert_jobs
    result = insert_jobs(SAMPLE_JOBS)
    flash(f"Loaded sample jobs — inserted: {result['inserted']}, skipped: {result['skipped']}.", "info")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
