from __future__ import annotations

import csv
import logging
from pathlib import Path
from typing import Any

from app.db.database import Database

logger = logging.getLogger(__name__)


class JobRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def upsert_jobs(self, jobs: list[dict[str, Any]]) -> int:
        sql = """
        INSERT INTO jobs (
            job_id, source, title, company, location, salary_min, salary_max, currency,
            contract_time, contract_type, category, description, url, date_posted, collected_at
        ) VALUES (
            :job_id, :source, :title, :company, :location, :salary_min, :salary_max, :currency,
            :contract_time, :contract_type, :category, :description, :url, :date_posted, :collected_at
        )
        ON CONFLICT(job_id) DO UPDATE SET
            source=excluded.source,
            title=excluded.title,
            company=excluded.company,
            location=excluded.location,
            salary_min=excluded.salary_min,
            salary_max=excluded.salary_max,
            currency=excluded.currency,
            contract_time=excluded.contract_time,
            contract_type=excluded.contract_type,
            category=excluded.category,
            description=excluded.description,
            url=excluded.url,
            date_posted=excluded.date_posted,
            collected_at=excluded.collected_at
        """
        with self.db.connect() as conn:
            conn.executemany(sql, jobs)
        logger.info("Upserted %s jobs", len(jobs))
        return len(jobs)

    def jobs_without_skills(self) -> list[dict[str, Any]]:
        sql = """
        SELECT j.job_id, j.description
        FROM jobs j
        LEFT JOIN skills s ON j.job_id = s.job_id
        WHERE s.job_id IS NULL
        """
        with self.db.connect() as conn:
            rows = conn.execute(sql).fetchall()
        return [dict(r) for r in rows]

    def save_skills(self, job_id: str, skills: list[tuple[str, float]]) -> None:
        sql = """
        INSERT INTO skills (job_id, skill, confidence)
        VALUES (?, ?, ?)
        ON CONFLICT(job_id, skill) DO UPDATE SET confidence=excluded.confidence
        """
        with self.db.connect() as conn:
            conn.executemany(sql, [(job_id, skill, confidence) for skill, confidence in skills])

    def fetch_jobs_with_skills(self) -> list[dict[str, Any]]:
        sql = """
        SELECT j.*, GROUP_CONCAT(s.skill, '|') AS skills
        FROM jobs j
        LEFT JOIN skills s ON j.job_id = s.job_id
        GROUP BY j.job_id
        """
        with self.db.connect() as conn:
            rows = conn.execute(sql).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["skills"] = item["skills"].split("|") if item["skills"] else []
            result.append(item)
        return result

    def export_ranked_csv(self, rows: list[dict[str, Any]], out_path: Path | str) -> None:
        path = Path(out_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        if not rows:
            path.write_text("", encoding="utf-8")
            return
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
