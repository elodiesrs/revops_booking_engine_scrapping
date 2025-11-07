"""
FastAPI application for Booking Engine Detector.
Provides WebSocket endpoint for real-time analysis.
"""

import asyncio
import logging
from typing import List
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from models.schemas import (
    AnalysisRequest,
    AnalysisResponse,
    AnalysisProgress,
    WebSocketMessage,
    HealthResponse,
)
from services.scraper import scrape_url
from services.detector import detect_booking_engine
from utils.patterns import load_patterns, get_total_providers_count

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API for detecting booking engine providers on hotel websites",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Load patterns on startup."""
    try:
        patterns = load_patterns()
        total = get_total_providers_count()
        logger.info(f"✅ Application started - {total} booking engine patterns loaded")
    except Exception as e:
        logger.error(f"❌ Failed to load patterns on startup: {e}")
        raise


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - basic status check."""
    return HealthResponse(
        status="ok",
        version=settings.app_version,
        patterns_loaded=get_total_providers_count(),
    )


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    try:
        patterns_count = get_total_providers_count()
        return HealthResponse(
            status="healthy",
            version=settings.app_version,
            patterns_loaded=patterns_count,
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unhealthy")


@app.post("/api/analyze", response_model=List[AnalysisResponse])
async def analyze_http(request: AnalysisRequest):
    """
    HTTP endpoint for batch URL analysis.
    Use this for simple cases without real-time progress.
    
    For real-time progress updates, use the WebSocket endpoint instead.
    """
    logger.info(f"HTTP analysis request: {len(request.urls)} URLs")
    
    results: List[AnalysisResponse] = []
    
    # Process URLs with concurrency limit
    semaphore = asyncio.Semaphore(settings.max_concurrent_scrapes)
    
    async def process_url(url: str) -> AnalysisResponse:
        async with semaphore:
            from services.scraper import scrape_with_booking_page_fallback
            homepage_data, booking_page_data = await scrape_with_booking_page_fallback(url)
            return detect_booking_engine(
                homepage_data, 
                request.enabledEngines,
                booking_page_data=booking_page_data
            )
    
    # Process all URLs concurrently
    tasks = [process_url(url) for url in request.urls]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Filter out exceptions and convert to responses
    final_results = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            logger.error(f"Error processing {request.urls[i]}: {result}")
            # Create error response
            final_results.append(
                AnalysisResponse(
                    url=request.urls[i],
                    engine=None,
                    method=None,
                    confidence=0.0,
                )
            )
        else:
            final_results.append(result)
    
    logger.info(f"HTTP analysis complete: {len(final_results)} results")
    return final_results


@app.websocket("/ws/analyze")
async def websocket_analyze(websocket: WebSocket):
    """
    WebSocket endpoint for real-time booking engine analysis.
    
    Protocol:
    1. Client sends: {"urls": [...], "enabledEngines": [...]}
    2. Server sends progress updates: {"type": "progress", "data": {...}}
    3. Server sends completion: {"type": "complete"}
    
    Progress updates include:
    - url: The URL being processed
    - status: "pending" | "analyzing" | "completed" | "error"
    - result: AnalysisResponse (when completed)
    - error: Error message (when error)
    """
    await websocket.accept()
    logger.info("WebSocket connection established")
    
    try:
        # Receive analysis request
        data = await websocket.receive_json()
        logger.info(f"Received WebSocket request: {data}")
        
        # Validate request
        try:
            request = AnalysisRequest(**data)
        except Exception as e:
            error_msg = f"Invalid request format: {str(e)}"
            logger.error(error_msg)
            await websocket.send_json(
                WebSocketMessage(
                    type="error",
                    message=error_msg,
                ).model_dump()
            )
            await websocket.close()
            return
        
        logger.info(
            f"Starting analysis: {len(request.urls)} URLs, "
            f"{len(request.enabledEngines)} enabled engines"
        )
        
        # Send initial pending status for all URLs
        for url in request.urls:
            progress = AnalysisProgress(
                url=url,
                status="pending",
            )
            await websocket.send_json(
                WebSocketMessage(
                    type="progress",
                    data=progress.model_dump(),
                ).model_dump()
            )
        
        # Process URLs with concurrency limit
        semaphore = asyncio.Semaphore(settings.max_concurrent_scrapes)
        
        async def process_url_with_updates(url: str):
            """Process a single URL and send progress updates."""
            async with semaphore:
                try:
                    # Send analyzing status
                    progress = AnalysisProgress(url=url, status="analyzing")
                    await websocket.send_json(
                        WebSocketMessage(
                            type="progress",
                            data=progress.model_dump(),
                        ).model_dump()
                    )
                    
                    # Scrape avec fallback sur page de booking
                    from services.scraper import scrape_with_booking_page_fallback
                    homepage_data, booking_page_data = await scrape_with_booking_page_fallback(url)
                    
                    # Detect avec les deux sources de données
                    result = detect_booking_engine(
                        homepage_data, 
                        request.enabledEngines,
                        booking_page_data=booking_page_data
                    )
                    
                    # Send completed status with result
                    progress = AnalysisProgress(
                        url=url,
                        status="completed",
                        result=result,
                    )
                    await websocket.send_json(
                        WebSocketMessage(
                            type="progress",
                            data=progress.model_dump(),
                        ).model_dump()
                    )
                    
                except Exception as e:
                    logger.error(f"Error processing {url}: {e}", exc_info=True)
                    
                    # Send error status
                    progress = AnalysisProgress(
                        url=url,
                        status="error",
                        error=str(e),
                    )
                    await websocket.send_json(
                        WebSocketMessage(
                            type="progress",
                            data=progress.model_dump(),
                        ).model_dump()
                    )
        
        # Process all URLs concurrently
        tasks = [process_url_with_updates(url) for url in request.urls]
        await asyncio.gather(*tasks, return_exceptions=True)
        
        # Send completion message
        await websocket.send_json(
            WebSocketMessage(
                type="complete",
                message="Analysis completed",
            ).model_dump()
        )
        
        logger.info("Analysis completed successfully")
        
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
        
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        try:
            await websocket.send_json(
                WebSocketMessage(
                    type="error",
                    message=f"Server error: {str(e)}",
                ).model_dump()
            )
        except:
            pass  # Client may have disconnected
        
    finally:
        try:
            await websocket.close()
        except:
            pass


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.debug else "An error occurred",
        },
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )

