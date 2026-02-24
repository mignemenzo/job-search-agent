from app.rank.ranker import JobRanker


PROFILE = {
    "target_titles": ["Data Scientist"],
    "must_have_skills": ["Python", "SQL"],
    "nice_to_have_skills": ["Spark"],
    "locations": ["Remote"],
    "keywords": ["insights"],
    "weights": {
        "title": 0.30,
        "location": 0.15,
        "must_have": 0.35,
        "nice_to_have": 0.10,
        "keywords": 0.10,
    },
}


def test_ranking_orders_best_match_first():
    ranker = JobRanker(PROFILE)
    jobs = [
        {
            "job_id": "1",
            "title": "Data Scientist",
            "company": "A",
            "location": "Remote",
            "description": "Drive insights with Python and SQL",
            "skills": ["Python", "SQL", "Spark"],
        },
        {
            "job_id": "2",
            "title": "Business Analyst",
            "company": "B",
            "location": "Onsite",
            "description": "Excel reporting",
            "skills": ["Excel"],
        },
    ]
    ranked = ranker.rank(jobs, top=2)
    assert ranked[0]["job_id"] == "1"
    assert ranked[0]["score"] > ranked[1]["score"]
