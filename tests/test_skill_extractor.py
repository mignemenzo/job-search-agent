from app.extract.extractor import SkillExtractor


def test_skill_extraction_known_text():
    extractor = SkillExtractor()
    text = "Need strong Python, SQL, pandas, scikit-learn and AWS for data science workflows"
    result = dict(extractor.extract(text))
    assert "Python" in result
    assert "SQL" in result
    assert "Pandas" in result
    assert "scikit-learn" in result
    assert "AWS" in result
    assert all(0.0 <= score <= 1.0 for score in result.values())
