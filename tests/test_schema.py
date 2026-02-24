import sqlite3

from app.db.database import Database


def test_schema_creation(tmp_path):
    db_path = tmp_path / "test.db"
    db = Database(db_path)
    db.init_schema()

    conn = sqlite3.connect(db_path)
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert "jobs" in tables
    assert "skills" in tables

    indexes = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='index'")}
    assert "idx_jobs_company" in indexes
    assert "idx_jobs_location" in indexes
    assert "idx_jobs_date_posted" in indexes
    assert "idx_skills_skill" in indexes
