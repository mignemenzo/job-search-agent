PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS jobs (
    job_id TEXT PRIMARY KEY,
    source TEXT NOT NULL,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    location TEXT NOT NULL,
    salary_min REAL,
    salary_max REAL,
    currency TEXT,
    contract_time TEXT,
    contract_type TEXT,
    category TEXT,
    description TEXT NOT NULL,
    url TEXT NOT NULL,
    date_posted TEXT,
    collected_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS skills (
    job_id TEXT NOT NULL,
    skill TEXT NOT NULL,
    confidence REAL NOT NULL,
    PRIMARY KEY (job_id, skill),
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_jobs_company ON jobs(company);
CREATE INDEX IF NOT EXISTS idx_jobs_location ON jobs(location);
CREATE INDEX IF NOT EXISTS idx_jobs_date_posted ON jobs(date_posted);
CREATE INDEX IF NOT EXISTS idx_skills_skill ON skills(skill);
