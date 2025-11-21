from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
import os
from app.db import init_db, get_db, Repository
from app.models import ContentJobRequest, JobResponse, JobListResponse, JobStatus
from app.pipeline import ContentAgent

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="SEO Content Generation Platform", description="AI-powered platform for generating SEO-optimized articles", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root():
    return {"message": "SEO Content Generation Platform API", "version": "1.0.0", "docs": "/docs"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/api/jobs", response_model=JobResponse, status_code=201)
def create_job(request: ContentJobRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    repo = Repository(db)
    job = repo.create_job(request)
    background_tasks.add_task(execute_background, job.id, db)
    return JobResponse(job=job)

@app.get("/api/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str, db: Session = Depends(get_db)):
    repo = Repository(db)
    job = repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    return JobResponse(job=job)

@app.get("/api/jobs", response_model=JobListResponse)
def list_jobs(limit: int = 100, offset: int = 0, db: Session = Depends(get_db)):
    repo = Repository(db)
    return JobListResponse(jobs=repo.list_jobs(limit, offset), total=repo.count_jobs())

@app.post("/api/jobs/{job_id}/resume", response_model=JobResponse)
def resume_job(job_id: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    repo = Repository(db)
    job = repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    background_tasks.add_task(resume_background, job_id, db)
    return JobResponse(job=job)

@app.get("/api/jobs/{job_id}/pdf")
async def download_pdf(job_id: str, db: Session = Depends(get_db)):
    repo = Repository(db)
    job = repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != JobStatus.COMPLETED or not job.article:
        raise HTTPException(status_code=400, detail="Job not completed or no article generated")
    pdf_path = job.article.get('pdf_path')
    if not pdf_path or not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail="PDF not found")
    filename = f"{job.article.get('title', 'article').replace(' ', '_')[:30]}_{job_id[:8]}.pdf"
    return FileResponse(path=pdf_path, filename=filename, media_type='application/pdf')

@app.get("/api/jobs/{job_id}/txt")
async def download_txt(job_id: str, db: Session = Depends(get_db)):
    repo = Repository(db)
    job = repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != JobStatus.COMPLETED or not job.article:
        raise HTTPException(status_code=400, detail="Job not completed or no article generated")
    txt_path = job.article.get('txt_path')
    if not txt_path or not os.path.exists(txt_path):
        raise HTTPException(status_code=404, detail="TXT file not found")
    filename = f"{job.article.get('title', 'article').replace(' ', '_')[:30]}_{job_id[:8]}.txt"
    return FileResponse(path=txt_path, filename=filename, media_type='text/plain')

def execute_background(job_id: str, db: Session):
    try:
        print(f"\n=== Starting background job {job_id} ===")
        agent = ContentAgent(db)
        agent.execute_job(job_id)
        print(f"=== Background job {job_id} completed ===\n")
    except Exception as e:
        print(f"\n=== ERROR: Background job {job_id} failed ===")
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        print(f"=== End of error for job {job_id} ===\n")

def resume_background(job_id: str, db: Session):
    try:
        agent = ContentAgent(db)
        agent.resume_job(job_id)
    except Exception as e:
        print(f"Background job resume {job_id} failed: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
