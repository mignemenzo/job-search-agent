from app.ingest.sources import ingest_local_json


def test_local_ingestion_loads_demo_data():
    jobs = ingest_local_json("data/demo_jobs.json")
    assert len(jobs) >= 30
    assert jobs[0]["source"] == "local_json"
    assert "collected_at" in jobs[0]
