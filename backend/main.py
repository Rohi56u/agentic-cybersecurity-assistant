"""FastAPI backend for the Agentic Cybersecurity Assistant."""

import os
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import json

from config import settings
from rag_system import initialize_knowledge_base
from agents import CybersecurityAgents
from analysis_engines import FileAnalyzer, URLAnalyzer, LogAnalyzer

# Configure logging
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Agentic Cybersecurity Assistant",
    description="Multi-agent system for security analysis and incident response",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
logger.info("Initializing RAG system...")
rag_system = initialize_knowledge_base()

logger.info("Initializing multi-agent system...")
agents = CybersecurityAgents(rag_system)

# Initialize analysis engines
file_analyzer = FileAnalyzer()
url_analyzer = URLAnalyzer()
log_analyzer = LogAnalyzer()

# Store analysis results (in production, use a database)
analysis_results = {}


# Request/Response Models
class FileAnalysisRequest(BaseModel):
    """Request model for file analysis."""
    file_name: str
    analysis_type: str = "comprehensive"


class URLAnalysisRequest(BaseModel):
    """Request model for URL analysis."""
    url: str
    check_reputation: bool = True


class LogAnalysisRequest(BaseModel):
    """Request model for log analysis."""
    log_content: str
    log_type: str = "system"


class AgentAnalysisRequest(BaseModel):
    """Request model for multi-agent analysis."""
    task: str
    analysis_type: str = "comprehensive"


class AnalysisResponse(BaseModel):
    """Response model for analysis results."""
    analysis_id: str
    timestamp: str
    status: str
    results: dict
    recommendations: list[str]


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Agentic Cybersecurity Assistant",
        "version": "1.0.0",
        "description": "Multi-agent system for security analysis and incident response",
        "endpoints": {
            "file_analysis": "/api/analyze/file",
            "url_analysis": "/api/analyze/url",
            "log_analysis": "/api/analyze/logs",
            "agent_analysis": "/api/analyze/agent",
            "results": "/api/results/{analysis_id}"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "rag_system": "initialized",
            "agents": "initialized",
            "analysis_engines": "initialized"
        }
    }


@app.post("/api/analyze/file")
async def analyze_file(file: UploadFile = File(...)):
    """Analyze uploaded file for security threats."""
    try:
        # Validate file size
        content = await file.read()
        if len(content) > settings.max_file_size:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds maximum allowed size of {settings.max_file_size} bytes"
            )

        # Validate file type
        file_ext = f".{file.filename.split('.')[-1]}" if "." in file.filename else ""
        if file_ext and file_ext not in settings.allowed_file_types:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not allowed. Allowed types: {', '.join(settings.allowed_file_types)}"
            )

        # Decode content
        try:
            file_content = content.decode('utf-8')
        except:
            file_content = str(content)

        # Perform analysis
        analysis_id = f"file_{datetime.now().timestamp()}"
        results = file_analyzer.analyze_file(file.filename, file_content)
        results["analysis_id"] = analysis_id

        # Store results
        analysis_results[analysis_id] = results

        logger.info(f"File analysis completed: {analysis_id}")

        return AnalysisResponse(
            analysis_id=analysis_id,
            timestamp=datetime.now().isoformat(),
            status="completed",
            results=results,
            recommendations=results.get("recommendations", [])
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error analyzing file: {str(e)}")


@app.post("/api/analyze/url")
async def analyze_url(request: URLAnalysisRequest):
    """Analyze URL for security threats."""
    try:
        # Validate URL
        if not request.url.startswith(("http://", "https://")):
            raise HTTPException(
                status_code=400,
                detail="Invalid URL format. URL must start with http:// or https://"
            )

        # Perform analysis
        analysis_id = f"url_{datetime.now().timestamp()}"
        results = url_analyzer.analyze_url(request.url)
        results["analysis_id"] = analysis_id

        # Store results
        analysis_results[analysis_id] = results

        logger.info(f"URL analysis completed: {analysis_id}")

        return AnalysisResponse(
            analysis_id=analysis_id,
            timestamp=datetime.now().isoformat(),
            status="completed",
            results=results,
            recommendations=results.get("recommendations", [])
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing URL: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error analyzing URL: {str(e)}")


@app.post("/api/analyze/logs")
async def analyze_logs(request: LogAnalysisRequest):
    """Analyze system logs for security incidents."""
    try:
        if not request.log_content.strip():
            raise HTTPException(
                status_code=400,
                detail="Log content cannot be empty"
            )

        # Perform analysis
        analysis_id = f"logs_{datetime.now().timestamp()}"
        results = log_analyzer.analyze_logs(request.log_content)
        results["analysis_id"] = analysis_id
        results["log_type"] = request.log_type

        # Store results
        analysis_results[analysis_id] = results

        logger.info(f"Log analysis completed: {analysis_id}")

        return AnalysisResponse(
            analysis_id=analysis_id,
            timestamp=datetime.now().isoformat(),
            status="completed",
            results=results,
            recommendations=[]
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing logs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error analyzing logs: {str(e)}")


@app.post("/api/analyze/agent")
async def run_agent_analysis(request: AgentAnalysisRequest, background_tasks: BackgroundTasks):
    """Run multi-agent security analysis."""
    try:
        if not request.task.strip():
            raise HTTPException(
                status_code=400,
                detail="Task cannot be empty"
            )

        analysis_id = f"agent_{datetime.now().timestamp()}"

        # Run analysis in background
        def run_analysis():
            try:
                result = agents.run_analysis(request.task)
                analysis_results[analysis_id] = {
                    "analysis_id": analysis_id,
                    "status": "completed",
                    "task": request.task,
                    "analysis_type": request.analysis_type,
                    "timestamp": datetime.now().isoformat(),
                    **result
                }
                logger.info(f"Agent analysis completed: {analysis_id}")
            except Exception as e:
                logger.error(f"Error in agent analysis: {str(e)}")
                analysis_results[analysis_id] = {
                    "analysis_id": analysis_id,
                    "status": "failed",
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }

        background_tasks.add_task(run_analysis)

        return {
            "analysis_id": analysis_id,
            "status": "processing",
            "message": "Analysis started. Check /api/results/{analysis_id} for results."
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting agent analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error starting analysis: {str(e)}")


@app.get("/api/results/{analysis_id}")
async def get_results(analysis_id: str):
    """Retrieve analysis results."""
    if analysis_id not in analysis_results:
        raise HTTPException(
            status_code=404,
            detail=f"Analysis with ID {analysis_id} not found"
        )

    return analysis_results[analysis_id]


@app.get("/api/knowledge-base/search")
async def search_knowledge_base(query: str, limit: int = 5):
    """Search the cybersecurity knowledge base."""
    try:
        if not query.strip():
            raise HTTPException(
                status_code=400,
                detail="Query cannot be empty"
            )

        docs = rag_system.retrieve(query, k=min(limit, 10))

        return {
            "query": query,
            "results_count": len(docs),
            "results": [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata
                }
                for doc in docs
            ]
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching knowledge base: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error searching knowledge base: {str(e)}")


@app.get("/api/stats")
async def get_statistics():
    """Get analysis statistics."""
    total_analyses = len(analysis_results)
    completed = sum(1 for r in analysis_results.values() if r.get("status") == "completed")
    failed = sum(1 for r in analysis_results.values() if r.get("status") == "failed")

    return {
        "total_analyses": total_analyses,
        "completed": completed,
        "failed": failed,
        "processing": total_analyses - completed - failed,
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower()
    )
