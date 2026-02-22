"""
Microservice Template
====================
Template for generating microservice code structure
"""

from pathlib import Path
from typing import Dict, Any
from jinja2 import Template


class MicroserviceTemplate:
    """Template generator for microservices"""
    
    def __init__(self):
        self.templates = {
            "main_app": self._main_app_template(),
            "model": self._model_template(),
            "service": self._service_template(),
            "router": self._router_template(),
        }
    
    def _main_app_template(self) -> str:
        """Main FastAPI application template"""
        return '''"""
{{ microservice_name }}
{{ "=" * microservice_name|length }}
{{ description }}

Author: MSIL Agentic AI Workbench
Generated: {{ timestamp }}
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import time

from src.api.routes import router
from src.config.database import engine, Base
from src.utils.logging import app_logger
from src.utils.metrics import setup_metrics

# Create database tables
Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle manager"""
    # Startup
    app_logger.info("Starting {{ microservice_name }}...")
    yield
    # Shutdown
    app_logger.info("Shutting down {{ microservice_name }}...")


app = FastAPI(
    title="{{ microservice_name }}",
    description="{{ description }}",
    version="{{ version }}",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests"""
    start_time = time.time()
    
    response = await call_next(request)
    
    duration_ms = (time.time() - start_time) * 1000
    
    app_logger.log_request(
        request_id=request.headers.get("X-Request-ID", "unknown"),
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=duration_ms
    )
    
    return response


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"error": {"code": "VALIDATION_ERROR", "message": str(exc)}}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    app_logger.log_error(exc, {"path": request.url.path})
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": {"code": "INTERNAL_ERROR", "message": "Internal server error"}}
    )


# Health check
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "{{ microservice_name }}"}


# Root
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint"""
    return {
        "service": "{{ microservice_name }}",
        "version": "{{ version }}",
        "docs": "/docs"
    }


# Include API routes
app.include_router(router, prefix="/api/v1")

# Setup metrics
setup_metrics(app)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''
    
    def _model_template(self) -> str:
        """SQLAlchemy model template"""
        return '''"""
Database Models
==============
"""

from sqlalchemy import Column, String, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

from src.config.database import Base


class BaseModel(Base):
    """Base model with common fields"""
    __abstract__ = True
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
'''
    
    def _service_template(self) -> str:
        """Service layer template"""
        return '''"""
Business Logic Services
======================
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException

from src.models.models import BaseModel


class BaseService:
    """Base service with CRUD operations"""
    
    def __init__(self, db: Session, model):
        self.db = db
        self.model = model
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List:
        """Get all records"""
        return self.db.query(self.model).filter(
            self.model.is_deleted == False
        ).offset(skip).limit(limit).all()
    
    def get_by_id(self, id: str):
        """Get record by ID"""
        record = self.db.query(self.model).filter(
            self.model.id == id,
            self.model.is_deleted == False
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail="Record not found")
        
        return record
    
    def create(self, obj_in):
        """Create new record"""
        db_obj = self.model(**obj_in.dict())
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj
    
    def update(self, id: str, obj_in):
        """Update record"""
        db_obj = self.get_by_id(id)
        
        for field, value in obj_in.dict(exclude_unset=True).items():
            setattr(db_obj, field, value)
        
        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj
    
    def delete(self, id: str):
        """Soft delete record"""
        db_obj = self.get_by_id(id)
        db_obj.is_deleted = True
        self.db.commit()
        return {"status": "deleted"}
'''
    
    def _router_template(self) -> str:
        """API router template"""
        return '''"""
API Routes
=========
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from src.config.database import get_db

router = APIRouter()


@router.get("/", tags=["API"])
async def api_root():
    """API root"""
    return {"message": "API v1"}
'''
    
    def render(self, template_name: str, context: Dict[str, Any]) -> str:
        """Render template with context"""
        if template_name not in self.templates:
            raise ValueError(f"Template {template_name} not found")
        
        template = Template(self.templates[template_name])
        return template.render(**context)
