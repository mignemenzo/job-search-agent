# JobSearchAgent Architecture

## Modules

- `app/db/`: SQLite schema management and repository helpers.
- `app/ingest/`: Source adapters (local JSON and safe web RSS ingestion).
- `app/extract/`: Deterministic taxonomy-based skill extraction.
- `app/rank/`: Profile-driven ranking with weighted components and explanations.
- `app/cli/`: `jobagent` command-line interface wiring full workflow.

## Data Flow

1. `jobagent init-db` creates SQLite schema in `data/jobsearch.db`.
2. `jobagent ingest --source local_json` or `--source web` upserts records into `jobs`.
3. `jobagent extract-skills` processes jobs lacking skills and fills `skills` table.
4. `jobagent rank --profile ...` loads jobs + skills, computes weighted score, prints explanations.
5. `jobagent export --format csv` writes ranked results to CSV.

## Storage

- **System of record**: SQLite.
- **Optional cache**: web raw responses in `data/cache/`.
- **Profiles**: JSON in `profiles/`.
