from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os
import uuid
import asyncio
from typing import Dict, Any

from crewai import Crew, Process
from agents import financial_analyst
from task import analyze_financial_document as analyze_financial_document_task
from tools import FinancialDocumentTool

# Simple in-memory job queue and result store
job_queue: "asyncio.Queue[Dict[str, Any]]" = asyncio.Queue()
job_results: Dict[str, Dict[str, Any]] = {}
worker_task = None


def run_crew(query: str, file_path: str = "data/sample.pdf") -> str:
    """
    Run the analysis crew on the given query and financial document.
    The PDF is first read to plain text, then passed to the crew as context.
    """
    document_text = FinancialDocumentTool.read_data_tool(path=file_path)

    financial_crew = Crew(
        agents=[financial_analyst],
        tasks=[analyze_financial_document_task],
        process=Process.sequential,
        memory=False,
    )

    # Provide both the user query and the extracted document text as context
    result = financial_crew.kickoff(
        {"query": query, "document_text": document_text}
    )
    return str(result)


async def job_worker() -> None:
    """Background worker that processes queued analysis jobs sequentially."""
    while True:
        job = await job_queue.get()
        job_id = job["job_id"]
        file_path = job["file_path"]
        query = job["query"]

        try:
            job_results[job_id] = {"status": "running"}
            analysis = run_crew(query=query, file_path=file_path)
            job_results[job_id] = {
                "status": "completed",
                "analysis": analysis,
                "query": query,
            }
        except Exception as e:
            job_results[job_id] = {
                "status": "failed",
                "error": str(e),
            }
        finally:
            # Clean up uploaded file once processing is finished
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except OSError:
                    # Best-effort cleanup; ignore failures
                    pass

            job_queue.task_done()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan - start and stop background worker."""
    global worker_task
    worker_task = asyncio.create_task(job_worker())
    yield
    # Cleanup on shutdown
    if worker_task:
        worker_task.cancel()
        try:
            await worker_task
        except asyncio.CancelledError:
            pass

app = FastAPI(title="Financial Document Analyzer", lifespan=lifespan)


@app.get("/")
async def root():
    """Serve the web interface"""
    return FileResponse("static/index.html")

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"message": "Financial Document Analyzer API is running"}


@app.post("/analyze")
async def enqueue_analysis(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights"),
):
    """
    Enqueue a financial document analysis job.

    Returns a job_id that can be used to poll for the result.
    """
    file_id = str(uuid.uuid4())
    file_path = os.path.join("data", f"financial_document_{file_id}.pdf")

    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)

        # Save uploaded file
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        # Validate query
        if not query:
            query = "Analyze this financial document for investment insights"

        # Create job and put it on the queue
        job_id = str(uuid.uuid4())
        await job_queue.put(
            {
                "job_id": job_id,
                "file_path": file_path,
                "query": query.strip(),
                "original_filename": file.filename,
            }
        )
        job_results[job_id] = {
            "status": "queued",
            "query": query.strip(),
            "file_processed": file.filename,
        }

        return {
            "status": "queued",
            "job_id": job_id,
            "message": "Analysis job has been queued. Use /result/{job_id} to fetch the result.",
        }

    except Exception as e:
        # If saving or queuing fails, try to clean up the file immediately
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError:
                pass
        raise HTTPException(
            status_code=500,
            detail=f"Error queueing financial document for analysis: {str(e)}",
        )


@app.get("/result/{job_id}")
async def get_result(job_id: str):
    """
    Retrieve the status and, when ready, the analysis result for a queued job.
    """
    result = job_results.get(job_id)
    if result is None:
        return {"status": "not_found", "job_id": job_id}
    return {"job_id": job_id, **result}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)