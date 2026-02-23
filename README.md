# Job Search AI Agent

A personal job search assistant built with Python, SQLite, and Flask. Collect job postings, automatically extract required skills from descriptions, and visualise trends through a clean web dashboard.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.x-black?logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-3-lightblue?logo=sqlite)

---

## Features

- **Job database** — store jobs from any source (manual entry, future API integrations)
- **Automatic skill extraction** — regex-based NLP pulls 35+ tech skills from job descriptions
- **Web dashboard** — live stats, top skills chart, recent jobs at a glance
- **Search & filter** — find jobs by keyword, location, or sort by salary
- **Skills analytics** — ranked bar chart of in-demand skills across all postings
- **Manual job entry** — add any job via a clean web form; skills auto-extracted on save

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| Web framework | Flask 3.x |
| Database | SQLite 3 |
| Frontend | Bootstrap 5, Chart.js |
| Skill extraction | Python `re` (regex) |

## Project Structure

```
job_search_agent/
├── data/               # SQLite database (auto-created, git-ignored)
├── templates/          # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html      # Dashboard
│   ├── jobs.html       # Jobs list with search/filter
│   ├── job_detail.html # Single job + skills
│   ├── skills.html     # Skills analytics
│   └── add_job.html    # Manual job entry form
├── schema.sql          # Database schema & indexes
├── database.py         # SQLite connection layer
├── init_db.py          # One-time DB setup
├── insert_jobs.py      # Job insertion with duplicate handling
├── skill_extractor.py  # Regex-based skill extraction
├── sample_data.py      # 12 realistic sample job postings
├── app.py              # Flask web application
├── setup_and_run.py    # One-command launcher (for local PC)
└── requirements.txt
```

## Quick Start (Local PC)

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/job-search-agent.git
cd job-search-agent

# Run everything in one command
python setup_and_run.py
```

Then open **http://localhost:5000** in your browser.

## Manual Setup

```bash
pip install -r requirements.txt
python init_db.py          # create the database
python insert_jobs.py      # load 12 sample jobs
python skill_extractor.py  # extract skills from descriptions
python app.py              # start the web server
```

## How Skill Extraction Works

The extractor scans each job description using word-boundary regex patterns (`\bpython\b`). This ensures "R" matches the programming language but not "REST" or "Redshift". Each skill has multiple alias patterns to handle variations (e.g. `postgres` and `postgresql` both map to **PostgreSQL**).

Skills currently detected include: Python, SQL, R, Scala, pandas, NumPy, scikit-learn, Power BI, Tableau, TensorFlow, PyTorch, AWS, Azure, GCP, Spark, Kafka, Airflow, dbt, Docker, Kubernetes, Snowflake, BigQuery, PostgreSQL, and more.

## Roadmap

- [ ] Fetch jobs automatically from Adzuna / RemoteOK API
- [ ] Match jobs against a personal skills profile
- [ ] Daily email digest of new matching jobs
- [ ] Salary trend charts over time
- [ ] Export to CSV

## License

MIT
