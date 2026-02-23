import re
from database import get_connection

SKILL_KEYWORDS = {
    # Languages
    "Python":       [r"\bpython\b"],
    "R":            [r"\bR\b"],
    "SQL":          [r"\bsql\b"],
    "Scala":        [r"\bscala\b"],
    "Java":         [r"\bjava\b"],
    # Data & Analytics
    "pandas":       [r"\bpandas\b"],
    "numpy":        [r"\bnumpy\b"],
    "scikit-learn": [r"\bscikit[-\s]?learn\b"],
    "Excel":        [r"\bexcel\b"],
    "DAX":          [r"\bdax\b"],
    # BI Tools
    "Power BI":     [r"\bpower\s*bi\b"],
    "Tableau":      [r"\btableau\b"],
    "Looker":       [r"\blooker\b"],
    "SSRS":         [r"\bssrs\b"],
    # ML / DL
    "TensorFlow":   [r"\btensorflow\b"],
    "PyTorch":      [r"\bpytorch\b"],
    "Hugging Face": [r"\bhugging\s*face\b"],
    "spaCy":        [r"\bspacy\b"],
    "MLflow":       [r"\bmlflow\b"],
    # Databases
    "PostgreSQL":   [r"\bpostgresql\b", r"\bpostgres\b"],
    "Snowflake":    [r"\bsnowflake\b"],
    "BigQuery":     [r"\bbigquery\b"],
    "MySQL":        [r"\bmysql\b"],
    "MongoDB":      [r"\bmongodb\b"],
    # Cloud
    "AWS":          [r"\baws\b", r"\bamazon\s+web\s+services\b"],
    "Azure":        [r"\bazure\b"],
    "GCP":          [r"\bgcp\b", r"\bgoogle\s+cloud\b"],
    # Data Engineering
    "Apache Spark": [r"\bspark\b", r"\bapache\s+spark\b"],
    "Apache Kafka": [r"\bkafka\b", r"\bapache\s+kafka\b"],
    "Airflow":      [r"\bairflow\b"],
    "dbt":          [r"\bdbt\b"],
    "Terraform":    [r"\bterraform\b"],
    # DevOps
    "Docker":       [r"\bdocker\b"],
    "Kubernetes":   [r"\bkubernetes\b", r"\bk8s\b"],
    "Git":          [r"\bgit\b"],
    # Other
    "REST API":     [r"\brest\s*api\b", r"\brestful\b"],
    "Mixpanel":     [r"\bmixpanel\b"],
    "Amplitude":    [r"\bamplitude\b"],
}


def extract_skills_from_text(text: str) -> list[dict]:
    if not text:
        return []
    found = []
    for skill_name, patterns in SKILL_KEYWORDS.items():
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                found.append({"skill": skill_name, "confidence": 0.9})
                break
    return found


def save_skills(job_id: str, skills: list[dict]):
    sql = """
        INSERT OR IGNORE INTO skills (job_id, skill, confidence)
        VALUES (?, ?, ?)
    """
    with get_connection() as conn:
        conn.executemany(sql, [(job_id, s["skill"], s["confidence"]) for s in skills])


def run_extraction():
    """Extract skills for all jobs that have none yet."""
    sql = """
        SELECT j.job_id, j.description
        FROM jobs j
        LEFT JOIN skills s ON j.job_id = s.job_id
        WHERE s.job_id IS NULL
    """
    with get_connection() as conn:
        rows = conn.execute(sql).fetchall()

    total = len(rows)
    print(f"Jobs needing skill extraction: {total}")
    for row in rows:
        skills = extract_skills_from_text(row["description"])
        save_skills(row["job_id"], skills)
        print(f"  {row['job_id']}: {len(skills)} skills found")
    print("Extraction complete.")


if __name__ == "__main__":
    run_extraction()
