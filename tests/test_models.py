import pytest
from app.models import (
    SERPResult, SERPAnalysis, ArticleOutline, OutlineSection,
    SEOMetadata, GeneratedArticle, ContentJobRequest, JobStatus,
    FAQItem, FAQSection
)

def test_serp_result():
    result = SERPResult(rank=1, url="https://example.com", title="Test Title", snippet="Test snippet")
    assert result.rank == 1
    assert result.url == "https://example.com"
    assert result.title == "Test Title"

def test_serp_analysis():
    results = [SERPResult(rank=1, url="https://example.com", title="Test", snippet="Test")]
    analysis = SERPAnalysis(
        results=results,
        primary_keywords=["test", "keyword"],
        secondary_keywords=["secondary"],
        common_topics=["Topic 1"],
        search_intent="informational",
        avg_title_length=50
    )
    assert len(analysis.results) == 1
    assert len(analysis.primary_keywords) == 2
    assert analysis.search_intent == "informational"

def test_outline_section():
    section = OutlineSection(
        level=2,
        title="Test Section",
        topics_to_cover=["Topic 1", "Topic 2"],
        target_word_count=300
    )
    assert section.level == 2
    assert len(section.topics_to_cover) == 2
    assert section.target_word_count == 300

def test_article_outline():
    sections = [OutlineSection(level=2, title="Section", topics_to_cover=["Topic"], target_word_count=200)]
    outline = ArticleOutline(
        title="Test Article",
        introduction_points=["Point 1"],
        sections=sections,
        conclusion_points=["Conclusion"],
        estimated_word_count=1500
    )
    assert outline.title == "Test Article"
    assert len(outline.sections) == 1
    assert outline.estimated_word_count == 1500

def test_seo_metadata():
    metadata = SEOMetadata(
        title_tag="Test Title",
        meta_description="This is a test meta description that is long enough to meet the minimum requirements of 150 characters which is needed for proper SEO optimization and search engine visibility.",
        primary_keyword="test keyword",
        secondary_keywords=["keyword1", "keyword2"],
        keyword_density=0.015
    )
    assert len(metadata.title_tag) <= 60
    assert 150 <= len(metadata.meta_description) <= 160
    assert metadata.keyword_density == 0.015

def test_content_job_request():
    request = ContentJobRequest(
        topic="test topic",
        target_word_count=1500,
        language="en"
    )
    assert request.topic == "test topic"
    assert request.target_word_count == 1500
    assert request.language == "en"

def test_faq_item():
    faq = FAQItem(question="What is this?", answer="This is a test answer.")
    assert faq.question == "What is this?"
    assert faq.answer == "This is a test answer."

def test_faq_section():
    items = [
        FAQItem(question="Q1?", answer="A1"),
        FAQItem(question="Q2?", answer="A2"),
        FAQItem(question="Q3?", answer="A3")
    ]
    faq_section = FAQSection(items=items)
    assert len(faq_section.items) == 3

def test_generated_article():
    article = GeneratedArticle(
        title="Test Article",
        content="This is test content with enough words to pass validation.",
        word_count=100,
        seo_metadata={"title_tag": "Test"},
        outline={"title": "Test"},
        linking_suggestions={"internal_links": []},
        quality_score=None,
        faq_section=None
    )
    assert article.title == "Test Article"
    assert article.word_count == 100
    assert article.faq_section is None

