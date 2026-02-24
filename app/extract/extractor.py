from __future__ import annotations

import re
from collections import defaultdict

from app.extract.taxonomy import SKILL_TAXONOMY


class SkillExtractor:
    def __init__(self) -> None:
        self.compiled = {
            skill: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
            for skill, patterns in SKILL_TAXONOMY.items()
        }

    def extract(self, text: str) -> list[tuple[str, float]]:
        if not text:
            return []

        scores = defaultdict(float)
        for skill, patterns in self.compiled.items():
            hits = sum(1 for pattern in patterns if pattern.search(text))
            if hits:
                confidence = min(1.0, 0.55 + (0.2 * hits))
                scores[skill] = confidence

        return sorted(scores.items(), key=lambda x: (-x[1], x[0]))
