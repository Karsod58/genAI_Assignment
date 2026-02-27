# Financial Document Analyzer

AI-powered financial document analysis using CrewAI and Ollama with local open-source LLMs.

## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Setup Instructions](#setup-instructions)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Bugs Fixed](#bugs-fixed)
- [Future Enhancements](#future-enhancements)
- [Troubleshooting](#troubleshooting)

## Overview

This application analyzes financial documents (PDFs) using AI agents powered by local Ollama models. It provides investment insights, risk assessments, and financial analysis without sending data to external APIs.

## Features

- **Local AI Processing**: Uses Ollama with llama3.2 model (no data sent to cloud)
- **PDF Analysis**: Extracts and analyzes financial documents
- **Web Interface**: Simple HTML form for document upload
- **REST API**: Programmatic access via FastAPI
- **Async Processing**: Queue-based job processing
- **Search Integration**: Optional Serper API for web search

## Architecture

### Components

```
┌─────────────────┐
│   Web Browser   │
│  (HTML Form)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   FastAPI       │
│   Server        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Async Queue    │
│  Worker         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   CrewAI        │
│   Agents        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Ollama API    │
│  (llama3.2)     │
└─────────────────┘
```

### File Structure

```
financial-document-analyzer-debug/
├── main.py                 # FastAPI server & queue worker
├── agents.py              # CrewAI agent definitions
├── task.py                # CrewAI task definitions
├── tools.py               # Custom tools (PDF reader, search)
├── .env                   # Environment configuration
├── requirements.txt       # Python dependencies
├── static/
│   └── index.html        # Web interface
├── data/                 # PDF storage directory
└── test_upload.py        # Testing script
```

## Setup Instructions

### Prerequisites

1. **Python 3.10+**
2. **Ollama** installed and running
3. **llama3.2 model** downloaded in Ollama

### Step 1: Install Ollama

Download and install from [ollama.ai](https://ollama.ai)

```bash
# Pull llama3.2 model
ollama pull llama3.2

# Verify Ollama is running
ollama list
```

### Step 2: Clone and Setup

```bash
cd financial-document-analyzer-debug

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure Environment

Create/edit `.env` file:

```env
OLLAMA_API_KEY=ollama
OLLAMA_MODEL_NAME=llama3.2
OLLAMA_API_BASE=http://localhost:11434/v1
SERPER_API_KEY=your_serper_key_here
```

### Step 4: Run the Application

```bash
python main.py
```

Server starts at: `http://localhost:8000`

## Usage

### Web Interface

1. Open browser to `http://localhost:8000`
2. Upload a financial PDF document
3. Enter your analysis query (or use default)
4. Click "Analyze Document"
5. Wait for results (polls every 2 seconds)

### Python API

```python
import requests

# Upload and analyze
url = "http://localhost:8000/analyze"
files = {"file": open("document.pdf", "rb")}
data = {"query": "What are the key financial highlights?"}

response = requests.post(url, files=files, data=data)
job_id = response.json()["job_id"]

# Check result
result = requests.get(f"http://localhost:8000/result/{job_id}")
print(result.json())
```

### Command Line Test

```bash
python test_upload.py
```

## API Documentation

### Endpoints

#### `GET /`
Returns the web interface HTML page.

**Response**: HTML page

---

#### `GET /health`
Health check endpoint.

**Response**:
```json
{
  "message": "Financial Document Analyzer API is running"
}
```

---

#### `POST /analyze`
Upload and analyze a financial document.

**Parameters**:
- `file` (form-data): PDF file to analyze
- `query` (form-data, optional): Analysis question

**Response**:
```json
{
  "status": "queued",
  "job_id": "uuid-string",
  "message": "Analysis job has been queued..."
}
```

**Example**:
```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@document.pdf" \
  -F "query=Analyze this financial document"
```

---

#### `GET /result/{job_id}`
Get analysis result for a job.

**Parameters**:
- `job_id` (path): Job ID from /analyze endpoint

**Response** (queued):
```json
{
  "job_id": "uuid",
  "status": "queued",
  "query": "...",
  "file_processed": "filename.pdf"
}
```

**Response** (running):
```json
{
  "job_id": "uuid",
  "status": "running"
}
```

**Response** (completed):
```json
{
  "job_id": "uuid",
  "status": "completed",
  "analysis": "Full analysis text...",
  "query": "..."
}
```

**Response** (failed):
```json
{
  "job_id": "uuid",
  "status": "failed",
  "error": "Error message"
}
```

---

## Bugs Fixed

### 1. **Import Error: `tool` from `crewai_tools`**

**Error**: 
```
ImportError: cannot import name 'tool' from 'crewai_tools'
```

**Root Cause**: Incorrect import path for the `@tool` decorator.

**Fix**: Changed import from `crewai_tools` to `crewai.tools`:
```python
# Before
from crewai_tools import tool

# After
from crewai.tools import tool
```

---

### 2. **Tool Object Not Callable**

**Error**:
```
TypeError: 'StructuredTool' object is not callable
```

**Root Cause**: `read_financial_document` decorated with `@tool` returns a tool object, not a callable function.

**Fix**: Created separate helper function for direct calls:
```python
@tool("Read Financial Document")
def read_financial_document(path: str) -> str:
    # Tool for agents
    ...

def read_pdf_file(path: str) -> str:
    # Regular function for direct calls
    ...
```

---

### 3. **Model Not Found: llama3**

**Error**:
```
Model llama3 not found: Error code: 404
```

**Root Cause**: 
- Model name mismatch (llama3 vs llama3.2)
- Server caching old environment variables
- `.env` file not being reloaded

**Fix**: 
1. Updated model name to `llama3.2`
2. Changed default in `agents.py` from `"llama3"` to `"llama3.2"`
3. Force-wrote `.env` file using PowerShell
4. Required full server restart (not just reload)

---

### 4. **Agent Trying to Read Non-existent Files**

**Error**:
```
PDF file not found at path: /Users/username/Documents/XYZ_Corporation_Financial_Report.pdf
```

**Root Cause**: Agent was using `read_financial_document` tool instead of using pre-extracted document text.

**Fix**: 
1. Removed `read_financial_document` from task tools
2. Updated task description to explicitly state document text is already provided
3. Modified to only use search tool if needed

```python
# Before
tools=[read_financial_document, search_tool]

# After
tools=[search_tool] if search_tool else []
```

---

### 5. **Memory Validation Error**

**Error**:
```
Tool 'Search memory' arguments validation failed
```

**Root Cause**: Agent had `memory=True` but no database backend configured.

**Fix**: Disabled memory feature:
```python
# In agents.py
memory=False

# In main.py Crew
memory=False
```

---

### 6. **SERPER_API_KEY Missing**

**Error**:
```
Error executing tool: 'SERPER_API_KEY'
```

**Root Cause**: SerperDevTool requires API key in environment.

**Fix**: Added SERPER_API_KEY to `.env` file.

---

### 7. **FastAPI Deprecation Warning**

**Warning**:
```
DeprecationWarning: on_event is deprecated
```

**Root Cause**: Using deprecated `@app.on_event("startup")`.

**Fix**: Migrated to lifespan context manager:
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    worker_task = asyncio.create_task(job_worker())
    yield
    worker_task.cancel()

app = FastAPI(lifespan=lifespan)
```

---

### 8. **Uvicorn Reload Warning**

**Warning**:
```
You must pass the application as an import string to enable 'reload'
```

**Fix**: Changed from app object to import string:
```python
# Before
uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

# After
uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
```

---

### 9. **Dependency Compilation Errors**

**Errors**: numpy, pandas, pydantic-core requiring GCC/Rust compilers.

**Fix**: Removed unused packages from requirements.txt:
- numpy
- pandas
- onnxruntime
- google-cloud packages
- pydantic (using version bundled with crewai)

---

## Future Enhancements

### Queue Worker Model with Redis/Celery

For production deployment with concurrent request handling:

#### Option 1: Redis Queue (Lightweight)

**Install**:
```bash
pip install redis rq
```

**Update `main.py`**:
```python
from redis import Redis
from rq import Queue

redis_conn = Redis(host='localhost', port=6379)
job_queue = Queue('financial_analysis', connection=redis_conn)

@app.post("/analyze")
async def enqueue_analysis(file: UploadFile, query: str):
    job = job_queue.enqueue(
        run_crew,
        query=query,
        file_path=file_path,
        job_timeout='30m'
    )
    return {"job_id": job.id}
```

**Run Worker**:
```bash
rq worker financial_analysis
```

---

#### Option 2: Celery (Production-Grade)

**Install**:
```bash
pip install celery redis
```

**Create `celery_app.py`**:
```python
from celery import Celery

celery_app = Celery(
    'financial_analyzer',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/0'
)

@celery_app.task
def analyze_document_task(file_path: str, query: str):
    return run_crew(query=query, file_path=file_path)
```

**Update `main.py`**:
```python
from celery_app import analyze_document_task

@app.post("/analyze")
async def enqueue_analysis(file: UploadFile, query: str):
    task = analyze_document_task.delay(file_path, query)
    return {"job_id": task.id}

@app.get("/result/{job_id}")
async def get_result(job_id: str):
    task = analyze_document_task.AsyncResult(job_id)
    if task.ready():
        return {"status": "completed", "result": task.result}
    return {"status": "running"}
```

**Run Worker**:
```bash
celery -A celery_app worker --loglevel=info
```

---

#### Option 3: RabbitMQ + Celery (Enterprise)

**Install**:
```bash
pip install celery[amqp]
```

**Configuration**:
```python
celery_app = Celery(
    'financial_analyzer',
    broker='amqp://guest:guest@localhost:5672//',
    backend='rpc://'
)
```

**Benefits**:
- Message persistence
- Better reliability
- Advanced routing
- Monitoring with Flower

---

### Scaling Recommendations

1. **Horizontal Scaling**: Run multiple worker processes
2. **Load Balancing**: Use nginx/HAProxy for API
3. **Caching**: Redis for result caching
4. **Database**: PostgreSQL for job persistence
5. **Monitoring**: Prometheus + Grafana
6. **Logging**: ELK stack or Loki

---

## Troubleshooting

### Server won't start

**Check**:
1. Virtual environment activated
2. All dependencies installed
3. Port 8000 not in use
4. Ollama running

```bash
# Check port
netstat -ano | findstr :8000

# Check Ollama
curl http://localhost:11434/api/tags
```

---

### Model not found

**Solution**:
```bash
# Pull model
ollama pull llama3.2

# Verify
ollama list

# Test
ollama run llama3.2 "Hello"
```

---

### Analysis fails

**Check**:
1. PDF file is valid
2. Ollama is responding
3. Check server logs for errors
4. Verify `.env` configuration

---

### Slow performance

**Solutions**:
1. Use smaller model (llama3.2:1b)
2. Reduce `max_iter` in agents
3. Disable search tool
4. Use GPU acceleration in Ollama

---

## License

MIT License

## Support

For issues and questions, please check the troubleshooting section or review the bugs fixed section.
