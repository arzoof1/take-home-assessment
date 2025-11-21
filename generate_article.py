import requests
import time
import sys
import os
from pathlib import Path

API_BASE = "http://localhost:8000"

def create_article(topic, word_count=1500, language="en"):
    print(f"\nCreating article: '{topic}'")
    print(f"   Target word count: {word_count}")
    
    response = requests.post(
        f"{API_BASE}/api/jobs",
        json={
            "topic": topic,
            "target_word_count": word_count,
            "language": language
        }
    )
    
    if response.status_code != 201:
        print(f"Error creating job: {response.text}")
        return None
    
    job = response.json()["job"]
    job_id = job["id"]
    print(f"Job created: {job_id}")
    return job_id

def check_status(job_id):
    response = requests.get(f"{API_BASE}/api/jobs/{job_id}")
    if response.status_code != 200:
        return None
    return response.json()["job"]

def wait_for_completion(job_id, check_interval=5):
    print(f"\nWaiting for article generation...")
    stages = {
        "pending": "Pending",
        "serp_analysis": "Analyzing search results",
        "outline_generation": "Generating outline",
        "content_generation": "Writing content",
        "validation": "Validating quality",
        "completed": "Completed",
        "failed": "Failed"
    }
    
    last_status = None
    while True:
        job = check_status(job_id)
        if not job:
            print("Could not check job status")
            return False
        
        status = job["status"]
        if status != last_status:
            print(f"   {stages.get(status, status)}")
            last_status = status
        
        if status == "completed":
            return True
        elif status == "failed":
            print(f"Job failed: {job.get('error_message', 'Unknown error')}")
            return False
        
        time.sleep(check_interval)

def download_files(job_id, output_dir="generated_articles"):
    print(f"\nDownloading files...")
    
    job = check_status(job_id)
    if not job or not job.get("article"):
        return None, None
    
    article = job.get("article", {})
    existing_pdf = article.get("pdf_path")
    existing_txt = article.get("txt_path")
    
    if existing_pdf and os.path.exists(existing_pdf):
        print(f"PDF already exists: {existing_pdf}")
        pdf_path = existing_pdf
    else:
        pdf_response = requests.get(f"{API_BASE}/api/jobs/{job_id}/pdf")
        if pdf_response.status_code == 200:
            if existing_pdf:
                pdf_filename = existing_pdf
            else:
                title = article.get("title", "article")
                safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()[:50]
                safe_title = safe_title.replace(' ', '_')
                Path(output_dir).mkdir(exist_ok=True)
                pdf_filename = f"{output_dir}/{safe_title}_{job_id[:8]}.pdf"
            with open(pdf_filename, 'wb') as f:
                f.write(pdf_response.content)
            pdf_path = pdf_filename
            print(f"PDF saved: {pdf_filename}")
        else:
            print(f"Error downloading PDF: {pdf_response.text}")
            pdf_path = None
    
    if existing_txt and os.path.exists(existing_txt):
        print(f"TXT already exists: {existing_txt}")
        txt_path = existing_txt
    else:
        txt_response = requests.get(f"{API_BASE}/api/jobs/{job_id}/txt")
        if txt_response.status_code == 200:
            if existing_txt:
                txt_filename = existing_txt
            else:
                title = article.get("title", "article")
                safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()[:50]
                safe_title = safe_title.replace(' ', '_')
                Path(output_dir).mkdir(exist_ok=True)
                txt_filename = f"{output_dir}/{safe_title}_{job_id[:8]}.txt"
            with open(txt_filename, 'wb') as f:
                f.write(txt_response.content)
            txt_path = txt_filename
            print(f"TXT saved: {txt_filename}")
        else:
            print(f"Error downloading TXT: {txt_response.text}")
            txt_path = None
    
    return pdf_path, txt_path

def show_article_info(job_id):
    job = check_status(job_id)
    if not job or not job.get("article"):
        return
    
    article = job["article"]
    seo = article.get("seo_metadata", {})
    quality = article.get("quality_score", {})
    
    print(f"\nArticle Information:")
    print(f"   Title: {article.get('title', 'N/A')}")
    print(f"   Word Count: {article.get('word_count', 0)}")
    print(f"   Primary Keyword: {seo.get('primary_keyword', 'N/A')}")
    print(f"   Keyword Density: {seo.get('keyword_density', 0):.2%}")
    if quality:
        print(f"   Quality Score: {quality.get('overall_score', 0):.1f}/100")
        print(f"   SEO Score: {quality.get('seo_score', 0):.1f}/100")

def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_article.py <article_topic> [word_count] [language]")
        print("\nExample:")
        print("  python generate_article.py 'best productivity tools for remote teams'")
        print("  python generate_article.py 'how to learn python' 2000")
        print("  python generate_article.py 'mejores herramientas de productividad' 1500 es")
        sys.exit(1)
    
    topic = sys.argv[1]
    word_count = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
    language = sys.argv[3] if len(sys.argv) > 3 else "en"
    
    print("=" * 60)
    print("SEO Article Generator")
    print("=" * 60)
    
    try:
        response = requests.get(f"{API_BASE}/health")
        if response.status_code != 200:
            print(f"\nServer is not running. Please start the server first:")
            print(f"   python -m uvicorn app.main:app --reload")
            sys.exit(1)
    except requests.exceptions.ConnectionError:
        print(f"\nCannot connect to server at {API_BASE}")
        print(f"   Please start the server first:")
        print(f"   python -m uvicorn app.main:app --reload")
        sys.exit(1)
    
    job_id = create_article(topic, word_count, language)
    if not job_id:
        sys.exit(1)
    
    if wait_for_completion(job_id):
        show_article_info(job_id)
        pdf_path, txt_path = download_files(job_id)
        if pdf_path and txt_path:
            print(f"\nSuccess! Article generated and saved:")
            print(f"  PDF: {pdf_path}")
            print(f"  TXT: {txt_path}")
        elif pdf_path:
            print(f"\nPDF saved: {pdf_path}")
            print(f"TXT download failed")
        elif txt_path:
            print(f"\nTXT saved: {txt_path}")
            print(f"PDF download failed")
        else:
            print(f"\nArticle generated but file downloads failed")
    else:
        print(f"\nArticle generation failed")
        sys.exit(1)

if __name__ == "__main__":
    main()

