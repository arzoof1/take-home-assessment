import re
import os
from datetime import datetime
from app.models import ContentJob, JobStatus, SERPAnalysis, ArticleOutline, GeneratedArticle
from app.db import Repository
from app.services import serp_service
from app.agents import serp_analyzer, outline_generator, content_writer, linking_strategist, quality_validator, faq_generator
from app.services import pdf_service

class ContentAgent:
    def __init__(self, db):
        self.db = db
        self.repo = Repository(db)
    
    def execute_job(self, job_id: str) -> ContentJob:
        job = self.repo.get_job(job_id)
        if not job:
            error_msg = f"Job {job_id} not found"
            print(f"ERROR: {error_msg}")
            raise ValueError(error_msg)
        try:
            print(f"Processing job {job_id}: {job.topic}")
            if job.status == JobStatus.PENDING:
                print(f"  Stage: SERP Analysis")
                job = self._run_serp(job)
            if job.status == JobStatus.SERP_ANALYSIS:
                print(f"  Stage: Outline Generation")
                job = self._run_outline(job)
            if job.status == JobStatus.OUTLINE_GENERATION:
                print(f"  Stage: Content Generation")
                job = self._run_content(job)
            if job.status == JobStatus.CONTENT_GENERATION:
                print(f"  Stage: Validation")
                job = self._run_validation(job)
            if job.status == JobStatus.VALIDATION:
                print(f"  Stage: Completing")
                self.repo.update_job_status(job_id, JobStatus.COMPLETED)
                job = self.repo.get_job(job_id)
                print(f"Job {job_id} completed successfully")
            return job
        except Exception as e:
            error_msg = f"Job {job_id} failed: {e}"
            print(f"ERROR: {error_msg}")
            import traceback
            traceback.print_exc()
            self.repo.update_job_status(job_id, JobStatus.FAILED, str(e))
            self.repo.increment_retry(job_id)
            raise Exception(error_msg)
    
    def _run_serp(self, job: ContentJob) -> ContentJob:
        try:
            self.repo.update_job_status(job.id, JobStatus.SERP_ANALYSIS)
            print(f"    Fetching SERP results for: {job.topic}")
            serp_results = serp_service.fetch_results(job.topic, 10)
            print(f"    Got {len(serp_results)} SERP results")
            serp_analysis = serp_analyzer.analyze(job.topic, serp_results)
            self.repo.save_data(job.id, 'serp_analysis', serp_analysis.dict())
            return self.repo.get_job(job.id)
        except Exception as e:
            print(f"    ERROR in SERP analysis: {e}")
            raise
    
    def _run_outline(self, job: ContentJob) -> ContentJob:
        try:
            self.repo.update_job_status(job.id, JobStatus.OUTLINE_GENERATION)
            print(f"    Generating outline for {job.target_word_count} words")
            serp_analysis = SERPAnalysis(**job.serp_analysis)
            outline = outline_generator.generate(job.topic, serp_analysis, job.target_word_count, job.id)
            print(f"    Outline generated: {outline.title} with {len(outline.sections)} sections")
            self.repo.save_data(job.id, 'outline', outline.dict())
            return self.repo.get_job(job.id)
        except Exception as e:
            print(f"    ERROR in outline generation: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def _run_content(self, job: ContentJob) -> ContentJob:
        try:
            self.repo.update_job_status(job.id, JobStatus.CONTENT_GENERATION)
            print(f"    Writing content ({job.target_word_count} words)...")
            serp_analysis = SERPAnalysis(**job.serp_analysis)
            outline = ArticleOutline(**job.outline)
            article = content_writer.write(job.topic, outline, serp_analysis, job.target_word_count, job.id)
            print(f"    Content written: {article.word_count} words")
            if article.word_count < job.target_word_count * 0.5:
                print(f"    WARNING: Content is only {article.word_count} words, expected ~{job.target_word_count}")
            self.repo.save_data(job.id, 'article', article.dict())
            return self.repo.get_job(job.id)
        except Exception as e:
            print(f"    ERROR in content generation: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def _run_validation(self, job: ContentJob) -> ContentJob:
        try:
            self.repo.update_job_status(job.id, JobStatus.VALIDATION)
            print(f"    Validating article quality...")
            article = GeneratedArticle(**job.article)
            serp_analysis = SERPAnalysis(**job.serp_analysis)
            primary_keyword = serp_analysis.primary_keywords[0] if serp_analysis.primary_keywords else job.topic
            quality_score = quality_validator.validate(article, primary_keyword)
            article.quality_score = quality_score.dict()
            print(f"    Quality score: {quality_score.overall_score}/100")
            article_dict = article.dict()
            safe_title = re.sub(r'[^\w\s-]', '', article.title)[:30].replace(' ', '_')
            base_path = f"generated_articles/{safe_title}_{job.id[:8]}"
            os.makedirs("generated_articles", exist_ok=True)
            existing_pdf = article_dict.get('pdf_path')
            existing_txt = article_dict.get('txt_path')
            if existing_pdf and os.path.exists(existing_pdf):
                try:
                    os.remove(existing_pdf)
                    print(f"    Removed existing PDF: {existing_pdf}")
                except Exception as e:
                    print(f"    Warning: Could not remove existing PDF: {e}")
            if existing_txt and os.path.exists(existing_txt):
                try:
                    os.remove(existing_txt)
                    print(f"    Removed existing TXT: {existing_txt}")
                except Exception as e:
                    print(f"    Warning: Could not remove existing TXT: {e}")
            print(f"    Generating PDF and TXT files...")
            print(f"    Base path: {base_path}")
            try:
                pdf_path = pdf_service.generate_pdf(article_dict, output_path=f"{base_path}.pdf", include_metadata=False)
                print(f"    PDF generated successfully: {pdf_path}")
                if not os.path.exists(pdf_path):
                    raise Exception(f"PDF file was not created at {pdf_path}")
            except Exception as e:
                print(f"    ERROR generating PDF: {e}")
                import traceback
                traceback.print_exc()
                raise
            try:
                txt_path = pdf_service.generate_txt(article_dict, output_path=f"{base_path}.txt")
                print(f"    TXT generated successfully: {txt_path}")
                if not os.path.exists(txt_path):
                    raise Exception(f"TXT file was not created at {txt_path}")
            except Exception as e:
                print(f"    ERROR generating TXT: {e}")
                import traceback
                traceback.print_exc()
                raise
            article_dict['pdf_path'] = pdf_path
            article_dict['txt_path'] = txt_path
            self.repo.save_data(job.id, 'article', article_dict)
            print(f"    Files saved to database: PDF={pdf_path}, TXT={txt_path}")
            return self.repo.get_job(job.id)
        except Exception as e:
            print(f"    ERROR in validation: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def resume_job(self, job_id: str) -> ContentJob:
        job = self.repo.get_job(job_id)
        if not job:
            raise ValueError(f"Job {job_id} not found")
        if job.status == JobStatus.COMPLETED:
            return job
        return self.execute_job(job_id)

