# SEO Content Generation Platform

AI-powered backend service for generating SEO-optimized articles at scale. Simply provide a topic and get a complete, publish-ready article with PDF and TXT exports.

## Table of Contents

- [Quick Start](#quick-start)
- [How to Use](#how-to-use)
- [Environment Configuration](#environment-configuration)
- [API Documentation](#api-documentation)
- [Application Structure](#application-structure)
- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Troubleshooting](#troubleshooting)

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the project root (see [Environment Configuration](#environment-configuration) for details):

```env
GROQ_API_KEY=your_groq_api_key_here
GOOGLE_SEARCH_API_KEY=your_google_api_key (optional)
GOOGLE_SEARCH_ENGINE_ID=your_engine_id (optional)
```

### 3. Start the Server

```bash
python -m uvicorn app.main:app --reload
```

Server will start at `http://localhost:8000`

### 4. Generate Your First Article

Open a new terminal and run:

```bash
python generate_article.py "best productivity tools for remote teams"
```

The PDF and TXT files will be automatically saved to the `generated_articles/` folder.

## How to Use

### Command Line Interface (CLI)

The easiest way to generate articles is using the CLI tool:

```bash
# Basic usage (default: 1500 words, English)
python generate_article.py "your article topic"

# Custom word count
python generate_article.py "how to learn python" 2000

# Different language
python generate_article.py "mejores herramientas" 1500 es

# Full syntax
python generate_article.py <topic> [word_count] [language]
```

**Parameters:**
- `topic` (required): The article topic or primary keyword
- `word_count` (optional): Target word count (default: 1500, range: 500-5000)
- `language` (optional): Language code (default: "en")

**Example Output:**
```
Creating article job...
Job created: job_abc123def456
Status: pending
Waiting for completion...
Status: serp_analysis
Status: outline_generation
Status: content_generation
Status: validation
Status: completed

Article Information:
Title: Best Productivity Tools for Remote Teams in 2024
Word Count: 1,523 words
Primary Keyword: productivity tools
Quality Score: 87/100

Downloading files...
PDF saved: generated_articles/Best_Productivity_Tools_job_abc123.pdf
TXT saved: generated_articles/Best_Productivity_Tools_job_abc123.txt

Success! Article generated and saved:
  PDF: generated_articles/Best_Productivity_Tools_job_abc123.pdf
  TXT: generated_articles/Best_Productivity_Tools_job_abc123.txt
```

### Generation Process

The system follows these stages:

1. **SERP Analysis** - Analyzes top 10 search results for your topic
   - Extracts primary and secondary keywords
   - Identifies common topics and themes
   - Determines search intent
   - Generates fallback data if API unavailable

2. **Outline Generation** - Creates structured article outline
   - Unique H1 title (varies each generation)
   - 5-8 H2 sections with varied structures
   - 2-4 H3 subsections per H2
   - Introduction and conclusion points

3. **Content Writing** - Generates SEO-optimized content
   - Human-like, natural writing style
   - Varied sentence structures and paragraph lengths
   - Primary keyword density: 1-2%
   - Incorporates secondary keywords naturally
   - Includes real-world examples and data

4. **Linking Strategy** - Suggests internal and external links
   - 3-5 internal link opportunities with anchor text
   - 2-4 authoritative external sources
   - Context for link placement

5. **FAQ Generation** - Creates FAQ section
   - 5-10 frequently asked questions
   - Extracted from SERP results
   - Concise, helpful answers

6. **Quality Validation** - Validates SEO compliance
   - Keyword density check
   - Header hierarchy validation
   - Meta description length
   - Overall quality score (0-100)

7. **File Export** - Generates PDF and TXT files
   - Professional PDF with formatting
   - Plain text version
   - Both include full content, metadata, FAQs, and linking suggestions

### Content Variability

Each article generation produces unique content:
- **Different outlines**: Varies structure approach (problem-solution, chronological, comparison, etc.)
- **Varied writing styles**: Rotates between authoritative, conversational, practical, etc.
- **Unique headings**: Section titles change with each generation
- **Different content**: Same topic produces different articles each time
- **Varied FAQs**: Questions and answers differ per generation

## Environment Configuration

### Required Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Required: Groq API Key for LLM operations
GROQ_API_KEY=your_groq_api_key_here

# Optional: Google Custom Search API (for real SERP data)
GOOGLE_SEARCH_API_KEY=your_google_api_key
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id

# Optional: Database URL (default: SQLite)
DATABASE_URL=sqlite:///./seo_agent.db

# Optional: Model Configuration
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_TEMPERATURE=0.7
GROQ_MAX_TOKENS=8192

# Optional: Word Count Limits
MIN_WORD_COUNT=500
MAX_WORD_COUNT=5000
DEFAULT_WORD_COUNT=1500

# Optional: SEO Settings
TARGET_KEYWORD_DENSITY_MIN=0.01
TARGET_KEYWORD_DENSITY_MAX=0.02
META_DESCRIPTION_MIN_LENGTH=150
META_DESCRIPTION_MAX_LENGTH=160
```

### Getting API Keys

**Groq API Key (Required):**
1. Visit [Groq Console](https://console.groq.com)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy and paste into `.env` file

**Google Custom Search API (Optional):**
1. Visit [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project or select existing
3. Enable Custom Search API
4. Create credentials (API Key)
5. Create a Custom Search Engine at [Google Programmable Search](https://programmablesearchengine.google.com)
6. Get your Search Engine ID
7. Add both to `.env` file

**Note:** If Google Search API is not configured, the system will use realistic fallback SERP data.

### Environment Variable Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GROQ_API_KEY` | Yes | - | API key for Groq LLM service |
| `GOOGLE_SEARCH_API_KEY` | No | - | Google Custom Search API key |
| `GOOGLE_SEARCH_ENGINE_ID` | No | - | Google Custom Search Engine ID |
| `DATABASE_URL` | No | `sqlite:///./seo_agent.db` | Database connection string |
| `GROQ_MODEL` | No | `llama-3.3-70b-versatile` | Groq model to use |
| `GROQ_TEMPERATURE` | No | `0.7` | LLM temperature (0.0-1.0) |
| `GROQ_MAX_TOKENS` | No | `8192` | Maximum tokens per request |
| `MIN_WORD_COUNT` | No | `500` | Minimum article word count |
| `MAX_WORD_COUNT` | No | `5000` | Maximum article word count |
| `DEFAULT_WORD_COUNT` | No | `1500` | Default word count |
| `TARGET_KEYWORD_DENSITY_MIN` | No | `0.01` | Minimum keyword density (1%) |
| `TARGET_KEYWORD_DENSITY_MAX` | No | `0.02` | Maximum keyword density (2%) |
| `META_DESCRIPTION_MIN_LENGTH` | No | `150` | Minimum meta description length |
| `META_DESCRIPTION_MAX_LENGTH` | No | `160` | Maximum meta description length |

## API Documentation

### Base URL

```
http://localhost:8000
```

### Interactive Documentation

Visit `http://localhost:8000/docs` for Swagger UI with interactive API testing.

### Authentication

Currently, no authentication is required. All endpoints are publicly accessible.

### Endpoints

#### 1. Create Job

Create a new article generation job.

**Endpoint:** `POST /api/jobs`

**Request Body:**
```json
{
  "topic": "best productivity tools for remote teams",
  "target_word_count": 1500,
  "language": "en"
}
```

**Parameters:**
- `topic` (string, required): Article topic or primary keyword
- `target_word_count` (integer, optional): Target word count (500-5000, default: 1500)
- `language` (string, optional): Language code (default: "en")

**Response:**
```json
{
  "job": {
    "id": "job_abc123def456",
    "topic": "best productivity tools for remote teams",
    "target_word_count": 1500,
    "language": "en",
    "status": "pending",
    "created_at": "2024-11-21T14:00:00",
    "updated_at": "2024-11-21T14:00:00",
    "completed_at": null,
    "serp_analysis": null,
    "outline": null,
    "article": null,
    "error_message": null,
    "retry_count": 0
  }
}
```

**Example (cURL):**
```bash
curl -X POST "http://localhost:8000/api/jobs" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "best productivity tools for remote teams",
    "target_word_count": 1500,
    "language": "en"
  }'
```

**Example (Python):**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/jobs",
    json={
        "topic": "best productivity tools for remote teams",
        "target_word_count": 1500,
        "language": "en"
    }
)
job_id = response.json()["job"]["id"]
print(f"Job created: {job_id}")
```

#### 2. Get Job Status

Get the current status and details of a job.

**Endpoint:** `GET /api/jobs/{job_id}`

**Response:**
```json
{
  "job": {
    "id": "job_abc123def456",
    "topic": "best productivity tools for remote teams",
    "target_word_count": 1500,
    "language": "en",
    "status": "completed",
    "created_at": "2024-11-21T14:00:00",
    "updated_at": "2024-11-21T14:05:00",
    "completed_at": "2024-11-21T14:05:00",
    "serp_analysis": { ... },
    "outline": { ... },
    "article": {
      "title": "Best Productivity Tools for Remote Teams in 2024",
      "content": "...",
      "word_count": 1523,
      "seo_metadata": { ... },
      "pdf_path": "generated_articles/Best_Productivity_Tools_job_abc123.pdf",
      "txt_path": "generated_articles/Best_Productivity_Tools_job_abc123.txt",
      ...
    },
    "error_message": null,
    "retry_count": 0
  }
}
```

**Job Statuses:**
- `pending`: Job created, waiting to start
- `serp_analysis`: Analyzing search results
- `outline_generation`: Creating article outline
- `content_generation`: Writing article content
- `validation`: Validating quality and SEO
- `completed`: Job finished successfully
- `failed`: Job failed with error

**Example:**
```bash
curl "http://localhost:8000/api/jobs/job_abc123def456"
```

#### 3. List All Jobs

Get a list of all jobs with pagination.

**Endpoint:** `GET /api/jobs`

**Query Parameters:**
- `limit` (integer, optional): Number of jobs to return (default: 100)
- `offset` (integer, optional): Number of jobs to skip (default: 0)

**Response:**
```json
{
  "jobs": [
    {
      "id": "job_abc123def456",
      "topic": "best productivity tools",
      "status": "completed",
      ...
    },
    ...
  ],
  "total": 42
}
```

**Example:**
```bash
curl "http://localhost:8000/api/jobs?limit=10&offset=0"
```

#### 4. Resume Job

Resume a failed or incomplete job.

**Endpoint:** `POST /api/jobs/{job_id}/resume`

**Response:**
```json
{
  "job": {
    "id": "job_abc123def456",
    "status": "serp_analysis",
    ...
  }
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/jobs/job_abc123def456/resume"
```

#### 5. Download PDF

Download the generated PDF file for a completed job.

**Endpoint:** `GET /api/jobs/{job_id}/pdf`

**Response:** PDF file (binary)

**Example:**
```bash
curl "http://localhost:8000/api/jobs/job_abc123def456/pdf" --output article.pdf
```

**Example (Python):**
```python
import requests

response = requests.get(f"http://localhost:8000/api/jobs/{job_id}/pdf")
with open("article.pdf", "wb") as f:
    f.write(response.content)
```

#### 6. Download TXT

Download the generated TXT file for a completed job.

**Endpoint:** `GET /api/jobs/{job_id}/txt`

**Response:** TXT file (text/plain)

**Example:**
```bash
curl "http://localhost:8000/api/jobs/job_abc123def456/txt" --output article.txt
```

#### 7. Health Check

Check if the API is running.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy"
}
```

#### 8. Root Endpoint

Get API information.

**Endpoint:** `GET /`

**Response:**
```json
{
  "message": "SEO Content Generation Platform API",
  "version": "1.0.0",
  "docs": "/docs"
}
```

### Complete Python Example

```python
import requests
import time

# Create job
response = requests.post(
    "http://localhost:8000/api/jobs",
    json={
        "topic": "best productivity tools for remote teams",
        "target_word_count": 1500,
        "language": "en"
    }
)
job = response.json()["job"]
job_id = job["id"]
print(f"Job created: {job_id}")

# Wait for completion
while True:
    response = requests.get(f"http://localhost:8000/api/jobs/{job_id}")
    job = response.json()["job"]
    print(f"Status: {job['status']}")
    
    if job["status"] == "completed":
        break
    elif job["status"] == "failed":
        print(f"Job failed: {job.get('error_message')}")
        break
    
    time.sleep(5)

# Download files
if job["status"] == "completed":
    # Download PDF
    pdf_response = requests.get(f"http://localhost:8000/api/jobs/{job_id}/pdf")
    with open("article.pdf", "wb") as f:
        f.write(pdf_response.content)
    print("PDF downloaded")
    
    # Download TXT
    txt_response = requests.get(f"http://localhost:8000/api/jobs/{job_id}/txt")
    with open("article.txt", "wb") as f:
        f.write(txt_response.content)
    print("TXT downloaded")
    
    # Display article info
    article = job["article"]
    print(f"\nTitle: {article['title']}")
    print(f"Word Count: {article['word_count']}")
    print(f"Quality Score: {article['quality_score']['overall_score']}/100")
```

## Application Structure

### Directory Structure

```
SEO Agent/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # FastAPI application and routes
│   ├── models.py            # Pydantic data models
│   ├── config.py            # Configuration settings
│   ├── db.py                # Database models and repository
│   ├── utils.py             # Utility classes (LLM, text processing)
│   ├── services.py          # External services (SERP, PDF, TXT)
│   ├── agents.py            # Content generation agents
│   └── pipeline.py           # Main orchestration pipeline
├── tests/
│   ├── __init__.py
│   ├── test_models.py       # Model tests
│   ├── test_agents.py       # Agent tests
│   ├── test_api.py          # API endpoint tests
│   └── test_seo_validation.py  # SEO validation tests
├── generated_articles/      # Output directory for PDFs and TXTs
├── generate_article.py       # CLI tool for article generation
├── example_usage.py         # Example API usage script
├── requirements.txt         # Python dependencies
├── pytest.ini              # Pytest configuration
├── .env                     # Environment variables (create this)
├── seo_agent.db            # SQLite database (auto-created)
└── README.md               # This file
```

### Core Components

#### 1. Models (`app/models.py`)

Pydantic models for data validation:
- `SERPResult`: Individual search result
- `SERPAnalysis`: Analyzed SERP data with keywords and topics
- `ArticleOutline`: Article structure with sections
- `GeneratedArticle`: Complete article with metadata
- `SEOMetadata`: SEO optimization data
- `LinkingSuggestions`: Internal and external link recommendations
- `QualityScore`: Content quality metrics
- `FAQSection`: FAQ items
- `ContentJob`: Job status and data
- `ContentJobRequest`: Job creation request

#### 2. Configuration (`app/config.py`)

Centralized settings using Pydantic Settings:
- API keys and credentials
- Model configuration
- SEO parameters
- Word count limits
- Database URL

#### 3. Database (`app/db.py`)

SQLAlchemy ORM for data persistence:
- `JobDB`: Database model for jobs
- `Repository`: Data access layer
- Job persistence at each stage
- Resume capability

#### 4. Utilities (`app/utils.py`)

Reusable utility classes:
- `LLMService`: Groq API wrapper for LLM operations
- `TextProcessor`: Text manipulation and analysis

#### 5. Services (`app/services.py`)

External service integrations:
- `SERPService`: Google Custom Search API integration with fallback
- `PDFService`: PDF generation using ReportLab
- `TXTService`: Plain text file generation

#### 6. Agents (`app/agents.py`)

Specialized content generation agents:
- `SERPAnalyzer`: Extracts keywords and topics from search results
- `OutlineGenerator`: Creates structured article outlines with variability
- `ContentWriter`: Generates SEO-optimized, human-like content
- `LinkingStrategist`: Suggests internal and external links
- `QualityValidator`: Validates SEO compliance and quality
- `FAQGenerator`: Generates FAQ sections from search results

#### 7. Pipeline (`app/pipeline.py`)

Orchestrates the content generation workflow:
- `ContentAgent`: Main orchestrator
- Stage-by-stage execution
- Error handling and retry logic
- File generation coordination

#### 8. API (`app/main.py`)

FastAPI application with endpoints:
- Job creation and management
- Status tracking
- File downloads
- Health checks

### Data Flow

```
User Request
    ↓
API Endpoint (main.py)
    ↓
ContentAgent (pipeline.py)
    ↓
┌─────────────────────────────────────┐
│ 1. SERPAnalyzer (agents.py)         │
│    → SERPService (services.py)      │
│    → Analyze results                 │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 2. OutlineGenerator (agents.py)    │
│    → Create structured outline      │
│    → Varied structure approach      │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 3. ContentWriter (agents.py)        │
│    → LLMService (utils.py)          │
│    → Generate content                │
│    → Varied writing style            │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 4. LinkingStrategist (agents.py)   │
│    → Generate link suggestions       │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 5. FAQGenerator (agents.py)         │
│    → Generate FAQ section            │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 6. QualityValidator (agents.py)    │
│    → Validate SEO compliance         │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 7. PDFService & TXTService         │
│    → Generate output files           │
└─────────────────────────────────────┘
    ↓
Repository (db.py)
    ↓
Response to User
```

### Design Patterns

1. **Agent-Based Architecture**: Specialized agents for each task
2. **Repository Pattern**: Data access abstraction
3. **Service Layer**: External service integration
4. **Pipeline Pattern**: Sequential stage execution
5. **Strategy Pattern**: Varied content generation approaches

## Features

### Core Features

- **SERP Analysis**: Analyzes top 10 search results for competitive research
- **Intelligent Outlining**: Creates structured outlines based on search intent
- **SEO Optimization**: Keyword density, meta tags, header hierarchy
- **Human-Like Writing**: Natural, engaging content that doesn't sound AI-generated
- **Content Variability**: Each generation produces unique content
- **Quality Validation**: Automated SEO and quality scoring
- **Linking Strategy**: Internal and external link suggestions
- **FAQ Generation**: Automatically generates relevant FAQs
- **PDF Export**: Professional PDF documents
- **TXT Export**: Plain text versions
- **Job Management**: Track and resume jobs
- **Error Handling**: Graceful degradation and retry logic

### SEO Features

- Primary keyword in title and first 100 words
- 1-2% keyword density (validated)
- Proper H1/H2/H3 hierarchy
- Optimized title tags (60 characters)
- Meta descriptions (150-160 characters)
- Secondary keyword integration
- Natural keyword placement

### Content Quality

- Varied sentence structures
- Mixed paragraph lengths
- Real-world examples
- Specific data points
- Engaging introductions
- Actionable conclusions
- Professional formatting

## Requirements

- Python 3.11+
- Groq API key (required)
- Google Custom Search API (optional, for real SERP data)
- 2GB+ RAM recommended
- Internet connection for API calls

## Installation

### Step-by-Step Installation

1. **Clone or navigate to project directory**
   ```bash
   cd "SEO Agent"
   ```

2. **Create virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   # Create .env file
   # Add your API keys (see Environment Configuration section)
   ```

5. **Initialize database**
   ```bash
   # Database is auto-created on first run
   python -m uvicorn app.main:app --reload
   ```

6. **Test the installation**
   ```bash
   # In another terminal
   python generate_article.py "test topic"
   ```

## Troubleshooting

### Server Not Running

**Error:**
```
Cannot connect to server at http://localhost:8000
```

**Solution:**
```bash
python -m uvicorn app.main:app --reload
```

### Job Failed

**Error:**
```
Job failed: [error message]
```

**Solutions:**
1. Check your Groq API key in `.env` file
2. Verify API key is valid and has credits
3. Check server logs for detailed error
4. Try resuming the job:
   ```bash
   curl -X POST "http://localhost:8000/api/jobs/{job_id}/resume"
   ```

### PDF/TXT Not Found

**Error:**
```
PDF not found
```

**Solution:**
- Wait for job to complete (status = "completed") before downloading
- Check if files exist in `generated_articles/` directory
- Verify job completed successfully

### Database Locked

**Error:**
```
Database is locked
```

**Solution:**
- Stop all running servers
- Delete `seo_agent.db` file (data will be lost)
- Restart server

### API Rate Limits

**Error:**
```
Rate limit exceeded
```

**Solution:**
- Wait a few minutes before retrying
- Check your Groq API quota
- Reduce concurrent requests

### Import Errors

**Error:**
```
ModuleNotFoundError: No module named 'app'
```

**Solution:**
- Ensure you're in the project root directory
- Activate virtual environment
- Install dependencies: `pip install -r requirements.txt`

## Tips for Best Results

1. **Be Specific**: "best productivity tools for remote teams" is better than "tools"
2. **Optimal Word Count**: 1500-2000 words works best for SEO
3. **Quality Scores**: Aim for 80+ overall score for best quality
4. **Review Output**: Always review generated content before publishing
5. **Multiple Articles**: Run multiple instances in parallel for batch generation
6. **Topic Variety**: Different topics produce completely different content structures

## License

This project is provided as-is for evaluation purposes.
#   t a k e - h o m e - a s s e s s m e n t  
 