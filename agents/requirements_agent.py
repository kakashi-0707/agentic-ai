"""
Requirements Agent
==================
Parses business requirements and extracts structured information
Converts natural language requirements into API specifications
"""

import json
from typing import Dict, Any
from agents.base_agent import BaseAgent
from config.settings import MSIL_DESIGN_PRINCIPLES
from utils.logger import get_logger

logger = get_logger(__name__)


class RequirementsAgent(BaseAgent):
    """
    Agent responsible for parsing and structuring requirements
    """
    
    def __init__(self):
        super().__init__(
            name="Requirements Agent",
            description="Parse business requirements and extract API specifications"
        )
    
    async def _execute_task(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse requirements and extract structured information
        
        Input format:
        {
            "name": "microservice name",
            "description": "detailed description",
            "category": "Customer/Operations/Sales/etc",
            "type": "new_microservice" or "enhancement"
        }
        """
        logger.info(f"Parsing requirements for: {input_data.get('name')}")
        
        # Build system prompt
        system_prompt = f"""You are a Requirements Analysis Expert for MSIL (Maruti Suzuki India Limited).
Your task is to analyze business requirements and extract structured information for microservices development.

MSIL Design Principles:
{chr(10).join(f'{i+1}. {p}' for i, p in enumerate(MSIL_DESIGN_PRINCIPLES))}

Extract the following information:
1. Microservice name and purpose
2. Business domain and category
3. Required API endpoints with methods and descriptions
4. Data entities and their relationships
5. Integration requirements (external systems, databases)
6. Security requirements
7. Performance requirements
8. Compliance requirements (OWASP, SOC, etc.)

Respond in JSON format."""
        
        user_prompt = f"""Analyze the following microservice requirement:

Name: {input_data.get('name', 'Unknown')}
Description: {input_data.get('description', 'No description provided')}
Category: {input_data.get('category', 'General')}
Type: {input_data.get('type', 'new_microservice')}

Additional Context:
{input_data.get('additional_context', 'None')}

Please provide a structured analysis following the specified format."""
        
        # Call LLM
        response = await self._call_llm(system_prompt, user_prompt)
        
        # Parse LLM response
        try:
            parsed_requirements = self._parse_llm_response(response)
        except Exception as e:
            logger.warning(f"Failed to parse LLM response as JSON: {e}")
            parsed_requirements = self._create_fallback_structure(input_data, response)
        
        # Enrich with metadata
        parsed_requirements['metadata'] = {
            'original_input': input_data,
            'agent': self.name,
            'design_principles_applied': MSIL_DESIGN_PRINCIPLES
        }
        
        return parsed_requirements
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response into structured format"""
        # Try to extract JSON from response
        try:
            # Look for JSON in markdown code blocks
            if "```json" in response:
                json_start = response.find("```json") + 7
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
                return json.loads(json_str)
            elif "```" in response:
                json_start = response.find("```") + 3
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
                return json.loads(json_str)
            else:
                # Try to parse entire response as JSON
                return json.loads(response)
        except json.JSONDecodeError:
            raise ValueError("Could not parse LLM response as JSON")
    
    def _create_fallback_structure(self, input_data: Dict[str, Any], llm_response: str) -> Dict[str, Any]:
        """Create fallback structure when JSON parsing fails"""
        return {
            "microservice": {
                "name": input_data.get('name', 'Unknown'),
                "description": input_data.get('description', ''),
                "category": input_data.get('category', 'General'),
                "type": input_data.get('type', 'new_microservice')
            },
            "api_endpoints": [],
            "data_entities": [],
            "integrations": [],
            "security_requirements": [
                "OAuth2 authentication",
                "JWT token validation",
                "HTTPS only",
                "Rate limiting"
            ],
            "performance_requirements": {
                "max_response_time_ms": 500,
                "throughput_rps": 1000
            },
            "compliance": ["OWASP", "SOC"],
            "raw_analysis": llm_response
        }
