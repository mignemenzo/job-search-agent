from datetime import datetime, timezone
from database import get_connection


def insert_job(job: dict) -> bool:
    """Insert a single job. Returns True if inserted, False if duplicate."""
    job.setdefault("collected_at", datetime.now(timezone.utc).isoformat())
    sql = """
        INSERT OR IGNORE INTO jobs
            (job_id, source, title, company, location,
             salary_min, salary_max, currency,
             contract_time, contract_type, category,
             description, url, date_posted, collected_at)
        VALUES
            (:job_id, :source, :title, :company, :location,
             :salary_min, :salary_max, :currency,
             :contract_time, :contract_type, :category,
             :description, :url, :date_posted, :collected_at)
    """
    with get_connection() as conn:
        cursor = conn.execute(sql, job)
        return cursor.rowcount == 1


def insert_jobs(jobs: list[dict]) -> dict:
    inserted = skipped = 0
    for job in jobs:
        if insert_job(job):
            inserted += 1
        else:
            skipped += 1
    print(f"Inserted: {inserted}  |  Skipped (duplicates): {skipped}")
    return {"inserted": inserted, "skipped": skipped}


if __name__ == "__main__":
    from sample_data import SAMPLE_JOBS
    insert_jobs(SAMPLE_JOBS)
