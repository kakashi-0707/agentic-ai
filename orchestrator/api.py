"""
FastAPI Application for Orchestrator API
========================================
REST API for controlling the workbench programmatically
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional
from datetime import datetime

from orchestrator.workflow_engine import WorkflowEngine, WorkflowStatus
from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="MSIL Agentic AI Workbench API",
    description="API for orchestrating microservices development",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global workflow engine
workflow_engine = WorkflowEngine()


class WorkflowRequest(BaseModel):
    """Workflow creation request"""
    name: str
    description: str
    category: str
    type: str = "new_microservice"
    additional_context: Optional[str] = None


class ApprovalRequest(BaseModel):
    """Approval request"""
    workflow_id: str
    approval_id: str
    approved: bool
    comments: Optional[str] = None


@app.get("/")
async def root():
    """API root"""
    return {
        "service": "MSIL Agentic AI Workbench API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """Health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "agents": len(workflow_engine.agents)
    }


@app.post("/workflows", status_code=202)
async def create_workflow(
    request: WorkflowRequest,
    background_tasks: BackgroundTasks
):
    """Create and start a new workflow"""
    
    requirements = {
        "name": request.name,
        "description": request.description,
        "category": request.category,
        "type": request.type,
        "additional_context": request.additional_context
    }
    
    # Start workflow in background
    background_tasks.add_task(
        workflow_engine.execute_workflow,
        requirements
    )
    
    return {
        "status": "accepted",
        "message": "Workflow started"
    }


@app.get("/workflows/{workflow_id}")
async def get_workflow(workflow_id: str):
    """Get workflow status"""
    
    workflow = workflow_engine.get_workflow_status(workflow_id)
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return {
        "workflow_id": workflow.workflow_id,
        "status": workflow.status,
        "created_at": workflow.created_at.isoformat(),
        "updated_at": workflow.updated_at.isoformat(),
        "errors": workflow.errors,
        "warnings": workflow.warnings
    }


@app.get("/workflows")
async def list_workflows():
    """List all workflows"""
    
    workflows = []
    for wf_id, wf in workflow_engine.active_workflows.items():
        workflows.append({
            "workflow_id": wf.workflow_id,
            "status": wf.status,
            "created_at": wf.created_at.isoformat()
        })
    
    return {"workflows": workflows, "total": len(workflows)}


@app.post("/workflows/{workflow_id}/cancel")
async def cancel_workflow(workflow_id: str):
    """Cancel a workflow"""
    
    success = await workflow_engine.cancel_workflow(workflow_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return {"status": "cancelled", "workflow_id": workflow_id}


@app.post("/approvals")
async def submit_approval(approval: ApprovalRequest):
    """Submit approval decision"""
    
    workflow = workflow_engine.get_workflow_status(approval.workflow_id)
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    # Record approval
    workflow.approvals[approval.approval_id] = approval.approved
    
    logger.info(
        f"Approval {'granted' if approval.approved else 'denied'} "
        f"for {approval.workflow_id}/{approval.approval_id}"
    )
    
    return {
        "status": "recorded",
        "approval_id": approval.approval_id,
        "approved": approval.approved
    }


@app.get("/agents")
async def list_agents():
    """List all available agents"""
    
    agents = []
    for name, agent in workflow_engine.agents.items():
        metrics = agent.get_metrics()
        agents.append({
            "name": name,
            "description": agent.description,
            "metrics": metrics
        })
    
    return {"agents": agents, "total": len(agents)}


@app.get("/config")
async def get_config():
    """Get workbench configuration"""
    
    return {
        "environment": settings.WORKBENCH_ENV,
        "llm_provider": settings.PRIMARY_LLM_PROVIDER,
        "llm_model": settings.LLM_MODEL,
        "hitl_enabled": settings.HITL_ENABLED,
        "security_scan_enabled": settings.SECURITY_SCAN_ENABLED,
        "max_concurrent_agents": settings.MAX_CONCURRENT_AGENTS
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
