import pytest
from app.agents import QualityValidator
from app.models import GeneratedArticle
from app.config import settings

def test_keyword_in_title():
    validator = QualityValidator()
    article = GeneratedArticle(
        title="Best Productivity Tools for Remote Teams",
        content="Best productivity tools for remote teams are essential. " * 50,
        word_count=500,
        seo_metadata={"keyword_density": 0.015, "meta_description": "This is a test meta description that meets length requirements"},
        outline={"title": "Test"},
        linking_suggestions={"internal_links": []},
        quality_score=None,
        faq_section=None
    )
    score = validator.validate(article, "productivity tools for remote teams")
    assert score.seo_score > 0
    issues = [i for i in score.issues if "keyword not in title" in i.lower()]
    assert len(issues) == 0

def test_keyword_not_in_title():
    validator = QualityValidator()
    article = GeneratedArticle(
        title="Random Article Title",
        content="Productivity tools are great. " * 50,
        word_count=500,
        seo_metadata={"keyword_density": 0.015, "meta_description": "This is a test meta description that meets length requirements"},
        outline={"title": "Test"},
        linking_suggestions={"internal_links": []},
        quality_score=None,
        faq_section=None
    )
    score = validator.validate(article, "productivity tools")
    issues = [i for i in score.issues if "keyword not in title" in i.lower()]
    assert len(issues) > 0

def test_keyword_density_validation():
    validator = QualityValidator()
    article = GeneratedArticle(
        title="Productivity Tools Guide",
        content="Productivity tools. " * 100,
        word_count=200,
        seo_metadata={"keyword_density": 0.005, "meta_description": "This is a test meta description that meets length requirements"},
        outline={"title": "Test"},
        linking_suggestions={"internal_links": []},
        quality_score=None,
        faq_section=None
    )
    score = validator.validate(article, "productivity tools")
    issues = [i for i in score.issues if "density" in i.lower() and "low" in i.lower()]
    assert len(issues) > 0

def test_h1_validation():
    validator = QualityValidator()
    article = GeneratedArticle(
        title="Test Article",
        content="## Section 1\n\nContent here.",
        word_count=500,
        seo_metadata={"keyword_density": 0.015, "meta_description": "This is a test meta description that meets length requirements"},
        outline={"title": "Test"},
        linking_suggestions={"internal_links": []},
        quality_score=None,
        faq_section=None
    )
    score = validator.validate(article, "test")
    issues = [i for i in score.issues if "h1" in i.lower()]
    assert len(issues) > 0

def test_meta_description_length():
    validator = QualityValidator()
    article = GeneratedArticle(
        title="Test Article",
        content="# Test Article\n\nContent. " * 50,
        word_count=500,
        seo_metadata={"keyword_density": 0.015, "meta_description": "Short"},
        outline={"title": "Test"},
        linking_suggestions={"internal_links": []},
        quality_score=None,
        faq_section=None
    )
    score = validator.validate(article, "test")
    issues = [i for i in score.issues if "meta description" in i.lower() and "short" in i.lower()]
    assert len(issues) > 0

def test_word_count_validation():
    validator = QualityValidator()
    article = GeneratedArticle(
        title="Test Article",
        content="Content. " * 10,
        word_count=100,
        seo_metadata={"keyword_density": 0.015, "meta_description": "This is a test meta description that meets length requirements"},
        outline={"title": "Test"},
        linking_suggestions={"internal_links": []},
        quality_score=None,
        faq_section=None
    )
    score = validator.validate(article, "test")
    issues = [i for i in score.issues if "word count" in i.lower() and "below" in i.lower()]
    assert len(issues) > 0

