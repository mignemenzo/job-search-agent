from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path

from app.db.database import Database, DEFAULT_DB_PATH
from app.db.repository import JobRepository
from app.extract.extractor import SkillExtractor
from app.ingest.sources import ingest_local_json, ingest_web_source
from app.rank.ranker import JobRanker

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def get_db_path() -> Path:
    return Path(os.getenv("JOBAGENT_DB_PATH", str(DEFAULT_DB_PATH)))


def cmd_init_db(args: argparse.Namespace) -> None:
    db = Database(args.db_path)
    db.init_schema()
    logger.info("Database initialized at %s", args.db_path)


def cmd_ingest(args: argparse.Namespace) -> None:
    db = Database(args.db_path)
    repo = JobRepository(db)

    if args.source == "local_json":
        jobs = ingest_local_json(args.local_file)
    else:
        jobs = ingest_web_source(
            args.web_url,
            rate_limit_seconds=args.rate_limit,
            user_agent=args.user_agent,
            dry_run=args.dry_run,
            cache_dir=args.cache_dir,
        )

    if not jobs:
        logger.info("No jobs ingested from source=%s", args.source)
        return

    repo.upsert_jobs(jobs)


def cmd_extract_skills(args: argparse.Namespace) -> None:
    db = Database(args.db_path)
    repo = JobRepository(db)
    extractor = SkillExtractor()

    pending_jobs = repo.jobs_without_skills()
    for job in pending_jobs:
        extracted = extractor.extract(job["description"])
        repo.save_skills(job["job_id"], extracted)

    logger.info("Extracted skills for %s jobs", len(pending_jobs))


def cmd_rank(args: argparse.Namespace) -> None:
    db = Database(args.db_path)
    repo = JobRepository(db)
    jobs = repo.fetch_jobs_with_skills()
    ranker = JobRanker.from_file(args.profile)
    ranked = ranker.rank(jobs, top=args.top)

    for idx, row in enumerate(ranked, start=1):
        print(f"{idx:02d}. {row['title']} @ {row['company']} | score={row['score']:.3f}")
        print(f"    {row['location']} | {row['url']}")
        print(f"    explanation={row['explanation']}")


def cmd_export(args: argparse.Namespace) -> None:
    db = Database(args.db_path)
    repo = JobRepository(db)
    jobs = repo.fetch_jobs_with_skills()
    ranker = JobRanker.from_file(args.profile)
    ranked = ranker.rank(jobs, top=args.top)

    if args.format != "csv":
        raise ValueError("Only csv export is currently supported")

    repo.export_ranked_csv(ranked, args.out)
    logger.info("Exported %s rows to %s", len(ranked), args.out)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jobagent", description="JobSearchAgent CLI")
    parser.add_argument("--db-path", default=str(get_db_path()))

    subparsers = parser.add_subparsers(dest="command", required=True)

    init_db_parser = subparsers.add_parser("init-db", help="Initialize sqlite database")
    init_db_parser.set_defaults(func=cmd_init_db)

    ingest_parser = subparsers.add_parser("ingest", help="Ingest jobs from a source")
    ingest_parser.add_argument("--source", choices=["local_json", "web"], required=True)
    ingest_parser.add_argument("--local-file", default="data/demo_jobs.json")
    ingest_parser.add_argument(
        "--web-url",
        default="https://weworkremotely.com/categories/remote-programming-jobs.rss",
    )
    ingest_parser.add_argument("--rate-limit", type=float, default=1.0)
    ingest_parser.add_argument("--user-agent", default="JobSearchAgent/1.0 (+https://example.com)")
    ingest_parser.add_argument("--dry-run", action="store_true")
    ingest_parser.add_argument("--cache-dir", default="data/cache")
    ingest_parser.set_defaults(func=cmd_ingest)

    extract_parser = subparsers.add_parser("extract-skills", help="Extract skills for jobs")
    extract_parser.set_defaults(func=cmd_extract_skills)

    rank_parser = subparsers.add_parser("rank", help="Rank jobs by profile")
    rank_parser.add_argument("--profile", required=True)
    rank_parser.add_argument("--top", type=int, default=20)
    rank_parser.set_defaults(func=cmd_rank)

    export_parser = subparsers.add_parser("export", help="Export ranked jobs")
    export_parser.add_argument("--format", choices=["csv"], default="csv")
    export_parser.add_argument("--out", required=True)
    export_parser.add_argument("--profile", default="profiles/miguel.json")
    export_parser.add_argument("--top", type=int, default=20)
    export_parser.set_defaults(func=cmd_export)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
