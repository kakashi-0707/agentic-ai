"""
HITL Interface - Human-in-the-Loop Control System
=================================================
FastAPI-based web interface for workflow monitoring and approval
"""

from fastapi import FastAPI, WebSocket, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from typing import Dict, List, Optional
from datetime import datetime
import asyncio
import json

from pydantic import BaseModel
from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)


class ApprovalRequest(BaseModel):
    """Approval request model"""
    workflow_id: str
    approval_id: str
    approved: bool
    comments: Optional[str] = None
    approver: str


class WorkflowOverview(BaseModel):
    """Workflow overview for dashboard"""
    workflow_id: str
    status: str
    created_at: datetime
    current_step: str
    progress: int


class HITLInterface:
    """
    Human-in-the-Loop interface for workflow control
    Provides web-based UI for monitoring and approving workflows
    """
    
    def __init__(self):
        self.app = self._create_app()
        self.active_connections: List[WebSocket] = []
        self.pending_approvals: Dict[str, Dict] = {}
        
        logger.info("HITL Interface initialized")
    
    def _create_app(self) -> FastAPI:
        """Create FastAPI application"""
        
        app = FastAPI(
            title="MSIL Agentic AI Workbench - HITL Interface",
            description="Human-in-the-Loop control interface",
            version="1.0.0"
        )
        
        # CORS middleware
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Routes
        app.get("/")(self.dashboard)
        app.get("/api/workflows")(self.get_workflows)
        app.get("/api/workflows/{workflow_id}")(self.get_workflow_detail)
        app.post("/api/approvals")(self.submit_approval)
        app.get("/api/approvals/pending")(self.get_pending_approvals)
        app.websocket("/ws")(self.websocket_endpoint)
        
        return app
    
    async def start(self):
        """Start the HITL interface"""
        import uvicorn
        
        config = uvicorn.Config(
            self.app,
            host=settings.WORKBENCH_HOST,
            port=settings.WORKBENCH_PORT,
            log_level=settings.LOG_LEVEL.lower()
        )
        
        server = uvicorn.Server(config)
        await server.serve()
    
    async def dashboard(self) -> HTMLResponse:
        """Serve the HITL dashboard"""
        html_content = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>MSIL Agentic AI Workbench - HITL Dashboard</title>
            <style>
                * {
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }
                
                body {
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: #333;
                    min-height: 100vh;
                }
                
                .header {
                    background: rgba(255, 255, 255, 0.95);
                    padding: 20px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }
                
                .header h1 {
                    color: #667eea;
                    font-size: 28px;
                }
                
                .header p {
                    color: #666;
                    margin-top: 5px;
                }
                
                .container {
                    max-width: 1400px;
                    margin: 30px auto;
                    padding: 0 20px;
                }
                
                .dashboard-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                    gap: 20px;
                    margin-bottom: 30px;
                }
                
                .card {
                    background: white;
                    border-radius: 10px;
                    padding: 25px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                    transition: transform 0.3s ease;
                }
                
                .card:hover {
                    transform: translateY(-5px);
                }
                
                .card h3 {
                    color: #667eea;
                    margin-bottom: 15px;
                    font-size: 20px;
                }
                
                .stat-number {
                    font-size: 42px;
                    font-weight: bold;
                    color: #764ba2;
                }
                
                .workflow-list {
                    background: white;
                    border-radius: 10px;
                    padding: 25px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                }
                
                .workflow-item {
                    padding: 15px;
                    border-bottom: 1px solid #eee;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                }
                
                .workflow-item:last-child {
                    border-bottom: none;
                }
                
                .status-badge {
                    padding: 5px 15px;
                    border-radius: 20px;
                    font-size: 12px;
                    font-weight: bold;
                    text-transform: uppercase;
                }
                
                .status-running {
                    background: #fef3c7;
                    color: #92400e;
                }
                
                .status-completed {
                    background: #d1fae5;
                    color: #065f46;
                }
                
                .status-awaiting {
                    background: #fecaca;
                    color: #991b1b;
                }
                
                .approval-section {
                    background: white;
                    border-radius: 10px;
                    padding: 25px;
                    margin-top: 20px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                }
                
                .approval-item {
                    background: #f9fafb;
                    padding: 20px;
                    border-radius: 8px;
                    margin-bottom: 15px;
                    border-left: 4px solid #667eea;
                }
                
                .btn {
                    padding: 10px 20px;
                    border: none;
                    border-radius: 5px;
                    font-weight: bold;
                    cursor: pointer;
                    transition: all 0.3s ease;
                    margin-right: 10px;
                }
                
                .btn-approve {
                    background: #10b981;
                    color: white;
                }
                
                .btn-approve:hover {
                    background: #059669;
                }
                
                .btn-reject {
                    background: #ef4444;
                    color: white;
                }
                
                .btn-reject:hover {
                    background: #dc2626;
                }
                
                .connection-status {
                    position: fixed;
                    top: 20px;
                    right: 20px;
                    padding: 10px 20px;
                    border-radius: 5px;
                    background: #10b981;
                    color: white;
                    font-weight: bold;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.2);
                }
                
                .agent-status {
                    display: flex;
                    flex-wrap: wrap;
                    gap: 10px;
                    margin-top: 15px;
                }
                
                .agent-badge {
                    padding: 8px 15px;
                    background: #e0e7ff;
                    color: #3730a3;
                    border-radius: 20px;
                    font-size: 13px;
                    font-weight: 600;
                }
            </style>
        </head>
        <body>
            <div class="connection-status" id="connectionStatus">🟢 Connected</div>
            
            <div class="header">
                <h1>🤖 MSIL Agentic AI Workbench</h1>
                <p>Human-in-the-Loop Control Interface</p>
            </div>
            
            <div class="container">
                <div class="dashboard-grid">
                    <div class="card">
                        <h3>Active Workflows</h3>
                        <div class="stat-number" id="activeWorkflows">0</div>
                        <p style="color: #666; margin-top: 10px;">Currently running</p>
                    </div>
                    
                    <div class="card">
                        <h3>Pending Approvals</h3>
                        <div class="stat-number" id="pendingApprovals">0</div>
                        <p style="color: #666; margin-top: 10px;">Awaiting review</p>
                    </div>
                    
                    <div class="card">
                        <h3>Completed Today</h3>
                        <div class="stat-number" id="completedToday">0</div>
                        <p style="color: #666; margin-top: 10px;">Successfully deployed</p>
                    </div>
                    
                    <div class="card">
                        <h3>Active Agents</h3>
                        <div class="agent-status">
                            <span class="agent-badge">Requirements</span>
                            <span class="agent-badge">Design</span>
                            <span class="agent-badge">Code Gen</span>
                            <span class="agent-badge">Testing</span>
                            <span class="agent-badge">Security</span>
                            <span class="agent-badge">DevOps</span>
                            <span class="agent-badge">Observability</span>
                            <span class="agent-badge">Documentation</span>
                        </div>
                    </div>
                </div>
                
                <div class="workflow-list">
                    <h3 style="color: #667eea; margin-bottom: 20px;">Recent Workflows</h3>
                    <div id="workflowList">
                        <div class="workflow-item">
                            <div>
                                <strong>MSDS Training APIs</strong>
                                <p style="color: #666; font-size: 14px;">Started 5 minutes ago</p>
                            </div>
                            <span class="status-badge status-running">Running</span>
                        </div>
                        <div class="workflow-item">
                            <div>
                                <strong>Service Payment Settlement</strong>
                                <p style="color: #666; font-size: 14px;">Completed 1 hour ago</p>
                            </div>
                            <span class="status-badge status-completed">Completed</span>
                        </div>
                    </div>
                </div>
                
                <div class="approval-section">
                    <h3 style="color: #667eea; margin-bottom: 20px;">⏳ Pending Approvals</h3>
                    <div id="approvalList">
                        <div class="approval-item">
                            <h4 style="margin-bottom: 10px;">Code Generation Approval</h4>
                            <p style="color: #666; margin-bottom: 15px;">Microservice: Customer Authentication Enhancement</p>
                            <p style="color: #666; margin-bottom: 15px; font-size: 14px;">
                                Generated 3 API endpoints with OAuth2 implementation. Security scan: ✅ Passed
                            </p>
                            <button class="btn btn-approve" onclick="approve('code_123')">✅ Approve</button>
                            <button class="btn btn-reject" onclick="reject('code_123')">❌ Reject</button>
                        </div>
                    </div>
                </div>
            </div>
            
            <script>
                // WebSocket connection
                const ws = new WebSocket('ws://localhost:8000/ws');
                
                ws.onopen = () => {
                    console.log('Connected to HITL interface');
                    document.getElementById('connectionStatus').textContent = '🟢 Connected';
                };
                
                ws.onclose = () => {
                    console.log('Disconnected from HITL interface');
                    document.getElementById('connectionStatus').textContent = '🔴 Disconnected';
                    document.getElementById('connectionStatus').style.background = '#ef4444';
                };
                
                ws.onmessage = (event) => {
                    const data = JSON.parse(event.data);
                    console.log('Received:', data);
                    updateDashboard(data);
                };
                
                function updateDashboard(data) {
                    if (data.type === 'workflow_update') {
                        // Update workflow counts
                        document.getElementById('activeWorkflows').textContent = data.active || 0;
                        document.getElementById('pendingApprovals').textContent = data.pending || 0;
                    }
                }
                
                function approve(id) {
                    ws.send(JSON.stringify({
                        type: 'approval',
                        id: id,
                        approved: true
                    }));
                    alert('Approval submitted!');
                }
                
                function reject(id) {
                    const reason = prompt('Please provide a reason for rejection:');
                    if (reason) {
                        ws.send(JSON.stringify({
                            type: 'approval',
                            id: id,
                            approved: false,
                            reason: reason
                        }));
                        alert('Rejection submitted!');
                    }
                }
            </script>
        </body>
        </html>
        """
        return HTMLResponse(content=html_content)
    
    async def get_workflows(self) -> List[WorkflowOverview]:
        """Get all workflows"""
        # TODO: Implement with actual workflow engine integration
        return []
    
    async def get_workflow_detail(self, workflow_id: str):
        """Get workflow details"""
        # TODO: Implement workflow detail retrieval
        return {"workflow_id": workflow_id, "status": "running"}
    
    async def submit_approval(self, approval: ApprovalRequest):
        """Submit approval decision"""
        logger.info(f"Approval received for {approval.workflow_id}: {approval.approved}")
        
        # TODO: Integrate with workflow engine
        
        # Broadcast to connected clients
        await self.broadcast({
            "type": "approval_submitted",
            "workflow_id": approval.workflow_id,
            "approved": approval.approved
        })
        
        return {"status": "success", "approval_id": approval.approval_id}
    
    async def get_pending_approvals(self):
        """Get all pending approvals"""
        return list(self.pending_approvals.values())
    
    async def websocket_endpoint(self, websocket: WebSocket):
        """WebSocket endpoint for real-time updates"""
        await websocket.accept()
        self.active_connections.append(websocket)
        
        logger.info(f"WebSocket client connected. Total connections: {len(self.active_connections)}")
        
        try:
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                logger.info(f"Received message: {message}")
                
                # Handle different message types
                if message.get('type') == 'approval':
                    # Process approval
                    pass
                
        except Exception as e:
            logger.error(f"WebSocket error: {str(e)}")
        finally:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket client disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Failed to send message: {str(e)}")
