"""
Base Agent Class
================
Abstract base class for all AI agents in the workbench
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime
import asyncio

from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.schema import HumanMessage, SystemMessage

from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)


class BaseAgent(ABC):
    """Base class for all AI agents"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.llm = self._initialize_llm()
        self.execution_count = 0
        self.total_execution_time = 0.0
        
        logger.info(f"Initialized agent: {self.name}")
    
    def _initialize_llm(self):
        """Initialize the LLM based on configuration"""
        if settings.PRIMARY_LLM_PROVIDER == "openai":
            return ChatOpenAI(
                model=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS,
                api_key=settings.OPENAI_API_KEY
            )
        elif settings.PRIMARY_LLM_PROVIDER == "azure":
            return AzureChatOpenAI(
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
                api_key=settings.AZURE_OPENAI_API_KEY,
                api_version=settings.AZURE_OPENAI_API_VERSION,
                azure_deployment=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS
            )
        elif settings.PRIMARY_LLM_PROVIDER == "anthropic":
            return ChatAnthropic(
                model=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS,
                api_key=settings.ANTHROPIC_API_KEY
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {settings.PRIMARY_LLM_PROVIDER}")
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's task
        
        Args:
            input_data: Input data for the agent
            
        Returns:
            Agent's output
        """
        start_time = datetime.now()
        
        logger.info(f"[{self.name}] Starting execution")
        
        try:
            # Validate input
            self._validate_input(input_data)
            
            # Execute agent-specific logic
            result = await self._execute_task(input_data)
            
            # Validate output
            self._validate_output(result)
            
            # Update metrics
            execution_time = (datetime.now() - start_time).total_seconds()
            self.execution_count += 1
            self.total_execution_time += execution_time
            
            logger.info(f"[{self.name}] Completed in {execution_time:.2f}s")
            
            return {
                "status": "success",
                "agent": self.name,
                "execution_time": execution_time,
                "timestamp": datetime.now().isoformat(),
                "data": result
            }
            
        except Exception as e:
            logger.error(f"[{self.name}] Execution failed: {str(e)}")
            raise
    
    @abstractmethod
    async def _execute_task(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Agent-specific execution logic
        Must be implemented by subclasses
        """
        pass
    
    def _validate_input(self, input_data: Dict[str, Any]):
        """Validate input data"""
        if not isinstance(input_data, dict):
            raise ValueError(f"Input must be a dictionary, got {type(input_data)}")
    
    def _validate_output(self, output_data: Dict[str, Any]):
        """Validate output data"""
        if not isinstance(output_data, dict):
            raise ValueError(f"Output must be a dictionary, got {type(output_data)}")
    
    async def _call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """
        Call the LLM with prompts
        
        Args:
            system_prompt: System instruction
            user_prompt: User query
            
        Returns:
            LLM response
        """
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        try:
            response = await self.llm.ainvoke(messages)
            return response.content
        except Exception as e:
            logger.error(f"LLM call failed: {str(e)}")
            raise
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get agent execution metrics"""
        avg_time = self.total_execution_time / self.execution_count if self.execution_count > 0 else 0
        
        return {
            "agent": self.name,
            "executions": self.execution_count,
            "total_time": self.total_execution_time,
            "average_time": avg_time
        }
