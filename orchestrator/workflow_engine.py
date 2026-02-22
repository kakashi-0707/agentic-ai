"""
Workflow Engine - Multi-Agent Orchestration Core
================================================
Coordinates multiple AI agents to execute complex workflows
with Human-in-the-Loop controls and state management
"""

import asyncio
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field

from agents.requirements_agent import RequirementsAgent
from agents.design_agent import DesignAgent
from agents.code_gen_agent import CodeGenerationAgent
from agents.testing_agent import TestingAgent
from agents.security_agent import SecurityAgent
from agents.devops_agent import DevOpsAgent
from agents.observability_agent import ObservabilityAgent
from agents.documentation_agent import DocumentationAgent
from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)


class WorkflowStatus(str, Enum):
    """Workflow execution status"""
    PENDING = "pending"
    RUNNING = "running"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class WorkflowState(BaseModel):
    """State maintained throughout the workflow"""
    workflow_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: WorkflowStatus = WorkflowStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    # Input
    requirements: Dict[str, Any] = Field(default_factory=dict)
    
    # Agent outputs
    parsed_requirements: Optional[Dict] = None
    design_artifacts: Optional[Dict] = None
    generated_code: Optional[Dict] = None
    test_artifacts: Optional[Dict] = None
    security_report: Optional[Dict] = None
    devops_config: Optional[Dict] = None
    observability_config: Optional[Dict] = None
    documentation: Optional[Dict] = None
    
    # HITL
    approval_requests: List[Dict] = Field(default_factory=list)
    approvals: Dict[str, bool] = Field(default_factory=dict)
    
    # Metadata
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        arbitrary_types_allowed = True


class WorkflowEngine:
    """
    Multi-agent workflow orchestration engine
    Implements LangGraph for state management and agent coordination
    """
    
    def __init__(self):
        self.memory = MemorySaver()
        self.agents = self._initialize_agents()
        self.graph = self._build_workflow_graph()
        self.active_workflows: Dict[str, WorkflowState] = {}
        
        logger.info("Workflow Engine initialized with %d agents", len(self.agents))
    
    def _initialize_agents(self) -> Dict[str, Any]:
        """Initialize all agents"""
        agents = {}
        
        if settings.REQUIREMENTS_AGENT_ENABLED:
            agents['requirements'] = RequirementsAgent()
        
        if settings.DESIGN_AGENT_ENABLED:
            agents['design'] = DesignAgent()
        
        if settings.CODE_GEN_AGENT_ENABLED:
            agents['code_gen'] = CodeGenerationAgent()
        
        if settings.TESTING_AGENT_ENABLED:
            agents['testing'] = TestingAgent()
        
        if settings.SECURITY_AGENT_ENABLED:
            agents['security'] = SecurityAgent()
        
        if settings.DEVOPS_AGENT_ENABLED:
            agents['devops'] = DevOpsAgent()
        
        if settings.OBSERVABILITY_AGENT_ENABLED:
            agents['observability'] = ObservabilityAgent()
        
        if settings.DOCUMENTATION_AGENT_ENABLED:
            agents['documentation'] = DocumentationAgent()
        
        return agents
    
    def _build_workflow_graph(self) -> StateGraph:
        """Build the workflow graph using LangGraph"""
        
        # Create a new graph
        workflow = StateGraph(WorkflowState)
        
        # Add nodes for each agent (use agent_ prefix to avoid state field conflicts)
        workflow.add_node("agent_requirements", self._execute_requirements_agent)
        workflow.add_node("agent_design", self._execute_design_agent)
        workflow.add_node("agent_code_gen", self._execute_code_gen_agent)
        workflow.add_node("agent_testing", self._execute_testing_agent)
        workflow.add_node("agent_security", self._execute_security_agent)
        workflow.add_node("agent_devops", self._execute_devops_agent)
        workflow.add_node("agent_observability", self._execute_observability_agent)
        workflow.add_node("agent_documentation", self._execute_documentation_agent)
        
        # Add HITL approval nodes
        workflow.add_node("hitl_code_approval", self._hitl_code_approval)
        workflow.add_node("hitl_deployment_approval", self._hitl_deployment_approval)
        
        # Define the workflow edges
        workflow.set_entry_point("agent_requirements")
        
        workflow.add_edge("agent_requirements", "agent_design")
        workflow.add_edge("agent_design", "agent_code_gen")
        
        # Conditional edge for code approval
        if settings.REQUIRE_APPROVAL_CODE_GEN:
            workflow.add_edge("agent_code_gen", "hitl_code_approval")
            workflow.add_conditional_edges(
                "hitl_code_approval",
                self._check_code_approval,
                {
                    "approved": "agent_testing",
                    "rejected": END,
                }
            )
        else:
            workflow.add_edge("agent_code_gen", "agent_testing")
        
        workflow.add_edge("agent_testing", "agent_security")
        workflow.add_edge("agent_security", "agent_observability")
        workflow.add_edge("agent_observability", "agent_documentation")
        
        # Conditional edge for deployment approval
        if settings.REQUIRE_APPROVAL_DEPLOYMENT:
            workflow.add_edge("agent_documentation", "hitl_deployment_approval")
            workflow.add_conditional_edges(
                "hitl_deployment_approval",
                self._check_deployment_approval,
                {
                    "approved": "agent_devops",
                    "rejected": END,
                }
            )
        else:
            workflow.add_edge("agent_documentation", "agent_devops")
        
        workflow.add_edge("agent_devops", END)
        
        return workflow.compile(checkpointer=self.memory)
    
    async def execute_workflow(
        self,
        requirements: Dict[str, Any],
        workflow_id: Optional[str] = None
    ) -> WorkflowState:
        """
        Execute the complete workflow
        
        Args:
            requirements: Input requirements
            workflow_id: Optional workflow ID for resuming
            
        Returns:
            Final workflow state
        """
        # Initialize state
        state = WorkflowState(
            workflow_id=workflow_id or str(uuid.uuid4()),
            requirements=requirements,
            status=WorkflowStatus.RUNNING
        )
        
        self.active_workflows[state.workflow_id] = state
        
        logger.info(f"Starting workflow {state.workflow_id}")
        
        try:
            # Execute the workflow graph
            config = {"configurable": {"thread_id": state.workflow_id}}
            
            async for event in self.graph.astream(state, config):
                logger.info(f"Workflow event: {event}")
                
                # Update state
                if isinstance(event, dict):
                    for key, value in event.items():
                        if hasattr(state, key):
                            setattr(state, key, value)
                
                state.updated_at = datetime.now()
            
            state.status = WorkflowStatus.COMPLETED
            logger.info(f"Workflow {state.workflow_id} completed successfully")
            
        except Exception as e:
            logger.error(f"Workflow {state.workflow_id} failed: {str(e)}")
            state.status = WorkflowStatus.FAILED
            state.errors.append(str(e))
            raise
        
        finally:
            self.active_workflows[state.workflow_id] = state
        
        return state
    
    async def _execute_requirements_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute requirements agent"""
        logger.info("Executing Requirements Agent")
        
        try:
            agent = self.agents.get('requirements')
            if agent:
                result = await agent.execute(state.requirements)
                state.parsed_requirements = result
                logger.info("Requirements Agent completed successfully")
            else:
                logger.warning("Requirements Agent not enabled")
                state.parsed_requirements = state.requirements
        except Exception as e:
            logger.error(f"Requirements Agent failed: {str(e)}")
            state.errors.append(f"Requirements Agent: {str(e)}")
            raise
        
        return state
    
    async def _execute_design_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute design agent"""
        logger.info("Executing Design Agent")
        
        try:
            agent = self.agents.get('design')
            if agent:
                result = await agent.execute(state.parsed_requirements)
                state.design_artifacts = result
                logger.info("Design Agent completed successfully")
        except Exception as e:
            logger.error(f"Design Agent failed: {str(e)}")
            state.errors.append(f"Design Agent: {str(e)}")
            raise
        
        return state
    
    async def _execute_code_gen_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute code generation agent"""
        logger.info("Executing Code Generation Agent")
        
        try:
            agent = self.agents.get('code_gen')
            if agent:
                # Pass both design artifacts and parsed requirements for context
                code_gen_input = {
                    **state.design_artifacts,
                    'parsed_requirements': state.parsed_requirements
                }
                result = await agent.execute(code_gen_input)
                state.generated_code = result
                logger.info("Code Generation Agent completed successfully")
        except Exception as e:
            logger.error(f"Code Generation Agent failed: {str(e)}")
            state.errors.append(f"Code Generation Agent: {str(e)}")
            raise
        
        return state
    
    async def _execute_testing_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute testing agent"""
        logger.info("Executing Testing Agent")
        
        try:
            agent = self.agents.get('testing')
            if agent:
                result = await agent.execute(state.generated_code)
                state.test_artifacts = result
                logger.info("Testing Agent completed successfully")
        except Exception as e:
            logger.error(f"Testing Agent failed: {str(e)}")
            state.errors.append(f"Testing Agent: {str(e)}")
            raise
        
        return state
    
    async def _execute_security_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute security agent"""
        logger.info("Executing Security Agent")
        
        try:
            agent = self.agents.get('security')
            if agent:
                result = await agent.execute(state.generated_code)
                state.security_report = result
                logger.info("Security Agent completed successfully")
        except Exception as e:
            logger.error(f"Security Agent failed: {str(e)}")
            state.errors.append(f"Security Agent: {str(e)}")
            raise
        
        return state
    
    async def _execute_devops_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute DevOps agent"""
        logger.info("Executing DevOps Agent")
        
        try:
            agent = self.agents.get('devops')
            if agent:
                result = await agent.execute(state.generated_code)
                state.devops_config = result
                logger.info("DevOps Agent completed successfully")
        except Exception as e:
            logger.error(f"DevOps Agent failed: {str(e)}")
            state.errors.append(f"DevOps Agent: {str(e)}")
            raise
        
        return state
    
    async def _execute_observability_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute observability agent"""
        logger.info("Executing Observability Agent")
        
        try:
            agent = self.agents.get('observability')
            if agent:
                result = await agent.execute(state.generated_code)
                state.observability_config = result
                logger.info("Observability Agent completed successfully")
        except Exception as e:
            logger.error(f"Observability Agent failed: {str(e)}")
            state.errors.append(f"Observability Agent: {str(e)}")
            raise
        
        return state
    
    async def _execute_documentation_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute documentation agent"""
        logger.info("Executing Documentation Agent")
        
        try:
            agent = self.agents.get('documentation')
            if agent:
                result = await agent.execute({
                    'requirements': state.parsed_requirements,
                    'design': state.design_artifacts,
                    'code': state.generated_code
                })
                state.documentation = result
                logger.info("Documentation Agent completed successfully")
        except Exception as e:
            logger.error(f"Documentation Agent failed: {str(e)}")
            state.errors.append(f"Documentation Agent: {str(e)}")
            raise
        
        return state
    
    async def _hitl_code_approval(self, state: WorkflowState) -> WorkflowState:
        """Request human approval for generated code"""
        logger.info("Requesting HITL approval for code generation")
        
        state.status = WorkflowStatus.AWAITING_APPROVAL
        
        approval_request = {
            'id': f"code_approval_{state.workflow_id}",
            'type': 'code_generation',
            'timestamp': datetime.now(),
            'artifacts': state.generated_code
        }
        
        state.approval_requests.append(approval_request)
        
        # In a real implementation, this would trigger a notification
        # and wait for user response through the HITL interface
        
        return state
    
    async def _hitl_deployment_approval(self, state: WorkflowState) -> WorkflowState:
        """Request human approval for deployment"""
        logger.info("Requesting HITL approval for deployment")
        
        state.status = WorkflowStatus.AWAITING_APPROVAL
        
        approval_request = {
            'id': f"deployment_approval_{state.workflow_id}",
            'type': 'deployment',
            'timestamp': datetime.now(),
            'config': state.devops_config
        }
        
        state.approval_requests.append(approval_request)
        
        return state
    
    def _check_code_approval(self, state: WorkflowState) -> str:
        """Check if code generation was approved"""
        approval_id = f"code_approval_{state.workflow_id}"
        
        if approval_id in state.approvals:
            return "approved" if state.approvals[approval_id] else "rejected"
        
        # Default behavior: auto-approve if configured
        if settings.HITL_AUTO_APPROVE_LOW_RISK:
            return "approved"
        
        # Wait for approval (in real implementation)
        return "approved"  # For demo purposes
    
    def _check_deployment_approval(self, state: WorkflowState) -> str:
        """Check if deployment was approved"""
        approval_id = f"deployment_approval_{state.workflow_id}"
        
        if approval_id in state.approvals:
            return "approved" if state.approvals[approval_id] else "rejected"
        
        return "approved"  # For demo purposes
    
    def get_workflow_status(self, workflow_id: str) -> Optional[WorkflowState]:
        """Get status of a workflow"""
        return self.active_workflows.get(workflow_id)
    
    async def cancel_workflow(self, workflow_id: str) -> bool:
        """Cancel a running workflow"""
        if workflow_id in self.active_workflows:
            state = self.active_workflows[workflow_id]
            state.status = WorkflowStatus.CANCELLED
            logger.info(f"Workflow {workflow_id} cancelled")
            return True
        return False
