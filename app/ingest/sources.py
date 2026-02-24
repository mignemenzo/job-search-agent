from __future__ import annotations

import json
import logging
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

REQUIRED_FIELDS = {
    "job_id",
    "source",
    "title",
    "company",
    "location",
    "salary_min",
    "salary_max",
    "currency",
    "contract_time",
    "contract_type",
    "category",
    "description",
    "url",
    "date_posted",
}


def _normalize_job(job: dict[str, Any]) -> dict[str, Any]:
    missing = REQUIRED_FIELDS - set(job)
    if missing:
        raise ValueError(f"Job is missing required fields: {sorted(missing)}")
    normalized = {key: job.get(key) for key in REQUIRED_FIELDS}
    normalized["collected_at"] = datetime.now(timezone.utc).isoformat()
    return normalized


def ingest_local_json(file_path: Path | str) -> list[dict[str, Any]]:
    path = Path(file_path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("Local JSON source must be a list of jobs")
    jobs = [_normalize_job(item) for item in payload]
    logger.info("Loaded %s jobs from local source %s", len(jobs), path)
    return jobs


def ingest_web_source(
    feed_url: str,
    *,
    rate_limit_seconds: float = 1.0,
    user_agent: str = "JobSearchAgent/1.0 (+https://example.com)",
    timeout: int = 10,
    dry_run: bool = False,
    cache_dir: Path | str | None = None,
) -> list[dict[str, Any]]:
    logger.info("Fetching web feed from %s", feed_url)
    if dry_run:
        logger.info("Dry run enabled; not making network request")
        return []

    req = urllib.request.Request(feed_url, headers={"User-Agent": user_agent})

    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:  # nosec B310
            content = response.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError) as exc:
        logger.warning("Web ingestion failed: %s", exc)
        return []

    time.sleep(rate_limit_seconds)

    if cache_dir:
        cache_path = Path(cache_dir)
        cache_path.mkdir(parents=True, exist_ok=True)
        filename = cache_path / f"web_feed_{int(time.time())}.xml"
        filename.write_text(content, encoding="utf-8")
        logger.info("Cached raw web response to %s", filename)

    try:
        root = ET.fromstring(content)
    except ET.ParseError as exc:
        logger.warning("Failed to parse feed XML: %s", exc)
        return []

    jobs: list[dict[str, Any]] = []
    for item in root.findall(".//item"):
        title = (item.findtext("title") or "Unknown title").strip()
        link = (item.findtext("link") or feed_url).strip()
        description = (item.findtext("description") or "").strip()
        pub_date = (item.findtext("pubDate") or "").strip()
        job = {
            "job_id": f"web-{abs(hash(link))}",
            "source": "web",
            "title": title,
            "company": "Unknown",
            "location": "Remote",
            "salary_min": None,
            "salary_max": None,
            "currency": None,
            "contract_time": None,
            "contract_type": None,
            "category": "Unknown",
            "description": description,
            "url": link,
            "date_posted": pub_date,
        }
        jobs.append(_normalize_job(job))

    logger.info("Parsed %s jobs from web RSS feed", len(jobs))
    return jobs
