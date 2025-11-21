from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class JobStatus(str, Enum):
    PENDING = "pending"
    SERP_ANALYSIS = "serp_analysis"
    OUTLINE_GENERATION = "outline_generation"
    CONTENT_GENERATION = "content_generation"
    VALIDATION = "validation"
    COMPLETED = "completed"
    FAILED = "failed"

class SERPResult(BaseModel):
    rank: int = Field(..., ge=1, le=100)
    url: str
    title: str
    snippet: str

class SERPAnalysis(BaseModel):
    results: List[SERPResult]
    primary_keywords: List[str]
    secondary_keywords: List[str]
    common_topics: List[str]
    search_intent: str
    avg_title_length: int

class OutlineSection(BaseModel):
    level: int = Field(..., ge=1, le=3)
    title: str
    topics_to_cover: List[str]
    target_word_count: int = Field(..., gt=0)

class ArticleOutline(BaseModel):
    title: str
    introduction_points: List[str]
    sections: List[OutlineSection]
    conclusion_points: List[str]
    estimated_word_count: int = Field(..., gt=0)

class SEOMetadata(BaseModel):
    title_tag: str = Field(..., max_length=60)
    meta_description: str = Field(..., min_length=150, max_length=160)
    primary_keyword: str
    secondary_keywords: List[str]
    keyword_density: float = Field(..., ge=0.0, le=1.0)

class InternalLink(BaseModel):
    anchor_text: str
    target_page: str
    context: str

class ExternalLink(BaseModel):
    url: str
    source_name: str
    context: str
    authority_type: str

class LinkingSuggestions(BaseModel):
    internal_links: List[InternalLink] = Field(..., min_length=3, max_length=5)
    external_links: List[ExternalLink] = Field(..., min_length=2, max_length=4)

class QualityScore(BaseModel):
    overall_score: float = Field(..., ge=0.0, le=100.0)
    seo_score: float = Field(..., ge=0.0, le=100.0)
    readability_score: float = Field(..., ge=0.0, le=100.0)
    structure_score: float = Field(..., ge=0.0, le=100.0)
    issues: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)

class FAQItem(BaseModel):
    question: str
    answer: str

class FAQSection(BaseModel):
    items: List[FAQItem] = Field(..., min_length=3, max_length=10)

class GeneratedArticle(BaseModel):
    title: str
    content: str
    word_count: int = Field(..., gt=0)
    seo_metadata: dict
    outline: dict
    linking_suggestions: dict
    quality_score: Optional[dict] = None
    faq_section: Optional[dict] = None

class ContentJobRequest(BaseModel):
    topic: str = Field(..., min_length=3)
    target_word_count: int = Field(1500, ge=500, le=5000)
    language: str = Field("en")

class ContentJob(BaseModel):
    id: str
    topic: str
    target_word_count: int
    language: str
    status: JobStatus = Field(default=JobStatus.PENDING)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    serp_analysis: Optional[Dict[str, Any]] = None
    outline: Optional[Dict[str, Any]] = None
    article: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    retry_count: int = Field(default=0)

class JobResponse(BaseModel):
    job: ContentJob

class JobListResponse(BaseModel):
    jobs: list[ContentJob]
    total: int

