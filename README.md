# JobSearchAgent

Personal job-search AI assistant that ingests jobs from configurable sources, stores them in SQLite, extracts normalized skills, and ranks jobs against your profile.

## Features

- SQLite-backed job + skill storage.
- Ingestion from:
  - local demo JSON (`data/demo_jobs.json`) for offline usage
  - web RSS source using standard-library HTTP/XML parsing with rate limiting, explicit user-agent, dry-run, and safe failure handling
- Deterministic skill extraction baseline (taxonomy + regex matching, confidence scores)
- Weighted ranking with score explanations
- CLI workflow (`jobagent`) for end-to-end processing and CSV export

## Repository Structure

- `app/` application modules
- `app/ingest/` ingestion sources
- `app/extract/` skill extraction
- `app/rank/` ranking logic
- `app/db/` sqlite schema and helpers
- `app/cli/` command-line entrypoint
- `tests/` pytest test suite
- `data/` demo jobs, sqlite db, cache
- `docs/` architecture docs

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -U pip
python -m pip install -e .[dev]  # offline-friendly fallback: python -m pip install -e . --no-build-isolation
```

## Quickstart

```bash
jobagent init-db
jobagent ingest --source local_json
jobagent extract-skills
jobagent rank --profile profiles/miguel.json --top 5
jobagent export --format csv --out exports/ranked_jobs.csv
```

## Optional Web Ingestion

```bash
jobagent ingest --source web --web-url "https://weworkremotely.com/categories/remote-programming-jobs.rss" --rate-limit 1.5 --cache-dir data/cache
```

Dry-run mode (no request sent):

```bash
jobagent ingest --source web --dry-run
```

## Configuration

Copy `.env.example` to `.env` and adjust as needed:

- `JOBAGENT_DB_PATH` default DB file path
- `JOBAGENT_ENABLE_LLM_EXTRACTOR` placeholder for optional future extractor

## Testing

```bash
python -m pytest
```

## Troubleshooting

- **`jobagent: command not found`**: run `python -m pip install -e .[dev]  # offline-friendly fallback: python -m pip install -e . --no-build-isolation` in active environment.
- **No rows from web source**: feed may be blocked or unavailable; local JSON source always works offline.
- **No skills extracted**: verify descriptions contain known taxonomy terms from `app/extract/taxonomy.py`.
