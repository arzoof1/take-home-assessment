import json
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import create_engine, Column, String, Integer, DateTime, Text, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.models import JobStatus, ContentJob, ContentJobRequest

engine = create_engine(settings.database_url, connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class JobDB(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True, index=True)
    topic = Column(String, nullable=False)
    target_word_count = Column(Integer, nullable=False)
    language = Column(String, nullable=False, default="en")
    status = Column(SQLEnum(JobStatus), nullable=False, default=JobStatus.PENDING)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    serp_analysis = Column(Text, nullable=True)
    outline = Column(Text, nullable=True)
    article = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, nullable=False, default=0)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class Repository:
    def __init__(self, db):
        self.db = db
    
    def create_job(self, request: ContentJobRequest) -> ContentJob:
        job_id = f"job_{uuid.uuid4().hex[:12]}"
        db_job = JobDB(id=job_id, topic=request.topic, target_word_count=request.target_word_count, language=request.language, status=JobStatus.PENDING, created_at=datetime.utcnow(), updated_at=datetime.utcnow())
        self.db.add(db_job)
        self.db.commit()
        self.db.refresh(db_job)
        return self._to_model(db_job)
    
    def get_job(self, job_id: str) -> Optional[ContentJob]:
        db_job = self.db.query(JobDB).filter(JobDB.id == job_id).first()
        return self._to_model(db_job) if db_job else None
    
    def list_jobs(self, limit: int = 100, offset: int = 0) -> List[ContentJob]:
        return [self._to_model(j) for j in self.db.query(JobDB).order_by(JobDB.created_at.desc()).limit(limit).offset(offset).all()]
    
    def count_jobs(self) -> int:
        return self.db.query(JobDB).count()
    
    def update_job_status(self, job_id: str, status: JobStatus, error_message: Optional[str] = None):
        db_job = self.db.query(JobDB).filter(JobDB.id == job_id).first()
        if db_job:
            db_job.status = status
            db_job.updated_at = datetime.utcnow()
            if error_message:
                db_job.error_message = error_message
            if status == JobStatus.COMPLETED:
                db_job.completed_at = datetime.utcnow()
            self.db.commit()
    
    def save_data(self, job_id: str, field: str, data: dict):
        db_job = self.db.query(JobDB).filter(JobDB.id == job_id).first()
        if db_job:
            setattr(db_job, field, json.dumps(data))
            db_job.updated_at = datetime.utcnow()
            self.db.commit()
    
    def increment_retry(self, job_id: str):
        db_job = self.db.query(JobDB).filter(JobDB.id == job_id).first()
        if db_job:
            db_job.retry_count += 1
            db_job.updated_at = datetime.utcnow()
            self.db.commit()
    
    def _to_model(self, db_job: JobDB) -> ContentJob:
        return ContentJob(id=db_job.id, topic=db_job.topic, target_word_count=db_job.target_word_count, language=db_job.language, status=db_job.status, created_at=db_job.created_at, updated_at=db_job.updated_at, completed_at=db_job.completed_at, serp_analysis=json.loads(db_job.serp_analysis) if db_job.serp_analysis else None, outline=json.loads(db_job.outline) if db_job.outline else None, article=json.loads(db_job.article) if db_job.article else None, error_message=db_job.error_message, retry_count=db_job.retry_count)

