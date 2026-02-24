from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _tokenize(value: str) -> set[str]:
    return {t.strip().lower() for t in value.replace("/", " ").replace("-", " ").split() if t.strip()}


class JobRanker:
    def __init__(self, profile: dict[str, Any]) -> None:
        self.profile = profile
        self.weights = profile.get(
            "weights",
            {
                "title": 0.30,
                "location": 0.15,
                "must_have": 0.35,
                "nice_to_have": 0.10,
                "keywords": 0.10,
            },
        )

    @classmethod
    def from_file(cls, profile_path: Path | str) -> "JobRanker":
        path = Path(profile_path)
        profile = json.loads(path.read_text(encoding="utf-8"))
        return cls(profile)

    def score_job(self, job: dict[str, Any]) -> dict[str, Any]:
        title_tokens = _tokenize(job.get("title", ""))
        target_title_tokens = set().union(*[_tokenize(t) for t in self.profile.get("target_titles", [])])
        title_score = len(title_tokens & target_title_tokens) / max(1, len(target_title_tokens))

        location_match = any(
            loc.lower() in job.get("location", "").lower() for loc in self.profile.get("locations", [])
        )
        location_score = 1.0 if location_match else 0.0

        job_skills = {s.lower() for s in job.get("skills", [])}
        must = {s.lower() for s in self.profile.get("must_have_skills", [])}
        nice = {s.lower() for s in self.profile.get("nice_to_have_skills", [])}
        must_score = len(job_skills & must) / max(1, len(must))
        nice_score = len(job_skills & nice) / max(1, len(nice))

        description = job.get("description", "").lower()
        keywords = [k.lower() for k in self.profile.get("keywords", [])]
        keyword_score = sum(1 for k in keywords if k in description) / max(1, len(keywords))

        total = (
            title_score * self.weights["title"]
            + location_score * self.weights["location"]
            + must_score * self.weights["must_have"]
            + nice_score * self.weights["nice_to_have"]
            + keyword_score * self.weights["keywords"]
        )

        explanation = {
            "title_overlap": round(title_score, 3),
            "location_match": location_match,
            "must_have_coverage": round(must_score, 3),
            "nice_to_have_coverage": round(nice_score, 3),
            "keyword_hits": round(keyword_score, 3),
        }

        return {
            **job,
            "score": round(total, 4),
            "explanation": json.dumps(explanation, sort_keys=True),
        }

    def rank(self, jobs: list[dict[str, Any]], top: int = 20) -> list[dict[str, Any]]:
        scored = [self.score_job(job) for job in jobs]
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top]
