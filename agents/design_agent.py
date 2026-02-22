"""
Design Agent
============
Creates architecture designs, API contracts (OpenAPI), and data models
"""

import json
from typing import Dict, Any
from pathlib import Path
from agents.base_agent import BaseAgent
from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)


class DesignAgent(BaseAgent):
    """
    Agent responsible for architectural design and API contract generation
    """
    
    def __init__(self):
        super().__init__(
            name="Design Agent",
            description="Create architecture designs and OpenAPI specifications"
        )
    
    async def _execute_task(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate architectural design and API specifications
        """
        logger.info("Generating architectural design...")
        
        microservice_info = input_data.get('data', {}).get('microservice', {})
        api_endpoints = input_data.get('data', {}).get('api_endpoints', [])
        
        # Generate OpenAPI specification
        openapi_spec = await self._generate_openapi_spec(microservice_info, api_endpoints)
        
        # Generate data models
        data_models = await self._generate_data_models(input_data.get('data', {}))
        
        # Generate architecture diagram (text representation)
        architecture = await self._generate_architecture(input_data.get('data', {}))
        
        # Generate database schema
        db_schema = await self._generate_db_schema(input_data.get('data', {}))
        
        # Save artifacts
        output_path = settings.get_output_path(microservice_info.get('name', 'microservice'))
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save OpenAPI spec
        openapi_file = output_path / "openapi.yaml"
        openapi_file.write_text(openapi_spec, encoding='utf-8')
        
        return {
            "openapi_spec": openapi_spec,
            "openapi_file": str(openapi_file),
            "data_models": data_models,
            "architecture": architecture,
            "db_schema": db_schema,
            "output_path": str(output_path)
        }
    
    async def _generate_openapi_spec(
        self,
        microservice_info: Dict[str, Any],
        api_endpoints: list
    ) -> str:
        """Generate OpenAPI 3.0 specification"""
        
        system_prompt = """You are an API Design Expert specializing in OpenAPI 3.0 specifications.
Generate a complete, production-ready OpenAPI specification following these requirements:

1. OpenAPI version 3.0.3
2. Complete info section with title, description, version, contact
3. Servers section with development and production URLs
4. Security schemes (OAuth2, JWT)
5. All paths with detailed operations (GET, POST, PUT, DELETE, PATCH)
6. Request/response schemas with examples
7. Error responses (400, 401, 403, 404, 500)
8. Tags for API organization
9. Reusable components (schemas, responses, parameters)

Follow REST best practices and MSIL API standards.
Output valid YAML format."""
        
        endpoints_str = "\n".join([
            f"- {ep.get('method', 'GET')} {ep.get('path', '')}: {ep.get('description', '')}"
            for ep in api_endpoints
        ])
        
        user_prompt = f"""Generate OpenAPI specification for:

Microservice: {microservice_info.get('name', 'Unknown')}
Description: {microservice_info.get('description', '')}
Category: {microservice_info.get('category', 'General')}

API Endpoints:
{endpoints_str if endpoints_str else 'Standard CRUD operations'}

Include:
- Health check endpoint
- Metrics endpoint
- Authentication/Authorization
- Pagination for list endpoints
- Filtering and sorting capabilities
- Rate limiting headers
"""
        
        response = await self._call_llm(system_prompt, user_prompt)
        
        # Clean up response (remove markdown if present)
        if "```yaml" in response:
            start = response.find("```yaml") + 7
            end = response.find("```", start)
            response = response[start:end].strip()
        elif "```" in response:
            start = response.find("```") + 3
            end = response.find("```", start)
            response = response[start:end].strip()
        
        return response
    
    async def _generate_data_models(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Generate data models/entities"""
        
        system_prompt = """You are a Data Modeling Expert.
Generate data models following these principles:

1. Clear entity definitions with attributes
2. Data types for each field
3. Relationships between entities
4. Constraints and validations
5. Indexes for performance
6. Audit fields (created_at, updated_at, created_by, etc.)

Output as JSON with entity definitions."""
        
        entities = requirements.get('data_entities', [])
        # Handle entities as list of dicts or list of strings
        if entities and isinstance(entities[0], dict):
            entity_names = [e.get('name', str(e)) for e in entities]
        else:
            entity_names = entities
        
        user_prompt = f"""Generate data models for:

Microservice: {requirements.get('microservice', {}).get('name')}
Entities: {', '.join(entity_names) if entity_names else 'Standard entities based on microservice purpose'}

Include:
- Primary and foreign keys
- Data types
- Constraints
- Indexes
- Relationships
"""
        
        response = await self._call_llm(system_prompt, user_prompt)
        
        try:
            if "```json" in response:
                start = response.find("```json") + 7
                end = response.find("```", start)
                return json.loads(response[start:end].strip())
            else:
                return json.loads(response)
        except:
            return {"models": response}
    
    async def _generate_architecture(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Generate architecture design"""
        
        system_prompt = """You are a Cloud Architecture Expert.
Design a microservices architecture following these principles:

1. API Gateway pattern
2. Service mesh for inter-service communication
3. Database per service
4. Event-driven architecture where appropriate
5. Circuit breaker pattern
6. Load balancing
7. Caching strategy
8. Message queues for async processing

Output as structured JSON."""
        
        user_prompt = f"""Design architecture for:

Microservice: {requirements.get('microservice', {}).get('name')}
Integrations: {requirements.get('integrations', [])}

Include:
- Components and their responsibilities
- Communication patterns
- Data flow
- Deployment strategy
- Scaling strategy
"""
        
        response = await self._call_llm(system_prompt, user_prompt)
        
        try:
            if "```json" in response:
                start = response.find("```json") + 7
                end = response.find("```", start)
                return json.loads(response[start:end].strip())
            else:
                return {"architecture": response}
        except:
            return {"architecture": response}
    
    async def _generate_db_schema(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Generate database schema"""
        
        return {
            "database_type": "postgresql",
            "schema": "public",
            "tables": [],
            "indexes": [],
            "relationships": []
        }
