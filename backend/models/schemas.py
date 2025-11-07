"""
Pydantic models for request/response validation.
Matches TypeScript interfaces from frontend.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Literal, Dict, Any
import re


class AnalysisRequest(BaseModel):
    """Request model for booking engine analysis."""
    
    urls: List[str] = Field(..., min_length=1, max_length=200)
    enabledEngines: List[str] = Field(..., min_length=1)
    
    @field_validator("urls")
    @classmethod
    def validate_urls(cls, v: List[str]) -> List[str]:
        """Validate that URLs are properly formatted."""
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
            r'localhost|'  # localhost
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE
        )
        
        validated_urls = []
        for url in v:
            # Add https:// if no protocol specified
            if not url.startswith(('http://', 'https://')):
                url = f'https://{url}'
            
            if not url_pattern.match(url):
                raise ValueError(f"Invalid URL format: {url}")
            
            validated_urls.append(url)
        
        return validated_urls


class AnalysisResponse(BaseModel):
    """Response model for individual URL analysis."""
    
    url: str
    engine: Optional[str] = None
    method: Optional[Literal["Script", "Iframe", "Data-attr", "CSS", "URL_Pattern"]] = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    propertyId: Optional[str] = Field(default=None, alias="propertyId")
    
    class Config:
        populate_by_name = True


class AnalysisProgress(BaseModel):
    """Progress update for WebSocket communication."""
    
    url: str
    status: Literal["pending", "analyzing", "completed", "error"]
    result: Optional[AnalysisResponse] = None
    error: Optional[str] = None


class WebSocketMessage(BaseModel):
    """WebSocket message wrapper."""
    
    type: Literal["progress", "complete", "error"]
    data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None


class ScrapedData(BaseModel):
    """Data structure for scraped website content."""
    
    url: str
    scripts: List[str] = Field(default_factory=list)
    iframes: List[str] = Field(default_factory=list)
    data_attributes: Dict[str, str] = Field(default_factory=dict)
    css_classes: List[str] = Field(default_factory=list)
    html: str = ""
    success: bool = True
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""
    
    status: str
    version: str = "1.0.0"
    patterns_loaded: int = 0

