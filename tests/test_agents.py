import pytest
from app.agents import SERPAnalyzer, OutlineGenerator, ContentWriter, QualityValidator, FAQGenerator
from app.models import SERPResult, SERPAnalysis, ArticleOutline, GeneratedArticle

def test_serp_analyzer():
    analyzer = SERPAnalyzer()
    results = [
        SERPResult(rank=1, url="https://example.com", title="Best Tools for Teams", snippet="Discover the best tools"),
        SERPResult(rank=2, url="https://example2.com", title="Productivity Tools Guide", snippet="Complete guide to tools")
    ]
    analysis = analyzer.analyze("productivity tools", results)
    assert len(analysis.results) == 2
    assert len(analysis.primary_keywords) > 0
    assert len(analysis.secondary_keywords) > 0
    assert len(analysis.common_topics) > 0
    assert analysis.search_intent in ["informational", "commercial"]

def test_outline_generator():
    generator = OutlineGenerator()
    serp_analysis = SERPAnalysis(
        results=[SERPResult(rank=1, url="https://test.com", title="Test", snippet="Test")],
        primary_keywords=["test", "keyword"],
        secondary_keywords=["secondary"],
        common_topics=["Topic 1", "Topic 2"],
        search_intent="informational",
        avg_title_length=50
    )
    outline = generator.generate("test topic", serp_analysis, 1500)
    assert outline.title
    assert len(outline.introduction_points) > 0
    assert len(outline.sections) > 0
    assert len(outline.conclusion_points) > 0
    assert outline.estimated_word_count == 1500

def test_quality_validator():
    validator = QualityValidator()
    article = GeneratedArticle(
        title="Test Article with Keyword",
        content="# Test Article\n\nThis is a test article with keyword in the first sentence. " * 20,
        word_count=500,
        seo_metadata={"keyword_density": 0.015, "meta_description": "This is a test meta description that meets length requirements"},
        outline={"title": "Test"},
        linking_suggestions={"internal_links": []},
        quality_score=None,
        faq_section=None
    )
    score = validator.validate(article, "keyword")
    assert score.overall_score >= 0
    assert score.overall_score <= 100
    assert score.seo_score >= 0
    assert score.readability_score >= 0
    assert score.structure_score >= 0

def test_faq_generator():
    generator = FAQGenerator()
    serp_analysis = SERPAnalysis(
        results=[
            SERPResult(rank=1, url="https://test.com", title="What is Test?", snippet="Test is a thing"),
            SERPResult(rank=2, url="https://test2.com", title="How to Use Test", snippet="Learn how to use test")
        ],
        primary_keywords=["test"],
        secondary_keywords=["testing"],
        common_topics=["Testing", "Usage"],
        search_intent="informational",
        avg_title_length=50
    )
    faq = generator.generate("test topic", serp_analysis)
    assert len(faq.items) >= 3
    assert len(faq.items) <= 10
    for item in faq.items:
        assert item.question
        assert item.answer
        assert len(item.question) > 0
        assert len(item.answer) > 0

