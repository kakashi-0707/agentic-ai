"""
Code Generation Agent
====================
Generates production-ready microservice code following MSIL design principles
"""

from typing import Dict, Any
from pathlib import Path
from agents.base_agent import BaseAgent
from config.settings import settings, MSIL_DESIGN_PRINCIPLES
from utils.logger import get_logger
from templates.microservice_template import MicroserviceTemplate

logger = get_logger(__name__)


class CodeGenerationAgent(BaseAgent):
    """
    Agent responsible for generating microservice source code
    """
    
    def __init__(self):
        super().__init__(
            name="Code Generation Agent",
            description="Generate production-ready microservice code"
        )
        self.template = MicroserviceTemplate()
    
    async def _execute_task(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate complete microservice codebase
        """
        logger.info("Generating microservice code...")
        
        design_data = input_data.get('data', {})
        openapi_spec = design_data.get('openapi_spec', '')
        data_models = design_data.get('data_models', {})
        architecture = design_data.get('architecture', {})
        
        # Extract microservice name from input_data context
        microservice_name = None
        if 'parsed_requirements' in input_data:
            req_data = input_data['parsed_requirements'].get('data', {})
            # Try different possible structures
            if 'microservice' in req_data and isinstance(req_data['microservice'], dict):
                microservice_name = req_data['microservice'].get('name')
            elif 'microservice_name' in req_data:
                microservice_name = req_data['microservice_name']
        
        # Use microservice name in output path
        if microservice_name:
            output_path = Path(f'./output/{microservice_name}')
        else:
            output_path = Path(design_data.get('output_path', './output/microservice'))
        
        # Generate code structure
        code_structure = await self._generate_code_structure(
            output_path,
            openapi_spec,
            data_models,
            architecture
        )
        
        # Determine primary entity name for routes
        primary_entity = self._get_primary_entity(data_models, microservice_name)
        
        # Generate API routes first (to get the route file name)
        routes = await self._generate_routes(output_path, openapi_spec, primary_entity, data_models)
        
        # Generate main application file (needs to know route file names)
        main_app = await self._generate_main_app(output_path, design_data, routes, primary_entity, microservice_name)
        
        # Generate models
        models = await self._generate_models(output_path, data_models)
        
        # Generate services
        services = await self._generate_services(output_path, data_models)
        
        # Generate database configuration
        db_config = await self._generate_db_config(output_path)
        
        # Generate configuration files
        config_files = await self._generate_configs(output_path)
        
        # Generate Dockerfile and docker-compose
        docker_files = await self._generate_docker_files(output_path)
        
        return {
            "output_path": str(output_path),
            "code_structure": code_structure,
            "main_app": main_app,
            "routes": routes,
            "models": models,
            "services": services,
            "db_config": db_config,
            "config_files": config_files,
            "docker_files": docker_files,
            "generated_files": self._get_generated_files(output_path)
        }
    
    async def _generate_code_structure(
        self,
        base_path: Path,
        openapi_spec: str,
        data_models: Dict,
        architecture: Dict
    ) -> Dict[str, Any]:
        """Generate the directory structure"""
        
        structure = {
            "src": ["api", "models", "services", "schemas", "utils", "config"],
            "tests": ["unit", "integration", "api"],
            "docs": [],
            "scripts": [],
            "config": []
        }
        
        # Create directories
        for parent, subdirs in structure.items():
            parent_path = base_path / parent
            parent_path.mkdir(parents=True, exist_ok=True)
            
            for subdir in subdirs:
                (parent_path / subdir).mkdir(parents=True, exist_ok=True)
                # Create __init__.py for Python packages
                (parent_path / subdir / "__init__.py").touch()
        
        # Create root __init__.py
        (base_path / "src" / "__init__.py").touch()
        
        return {"structure": structure, "base_path": str(base_path)}
    
    def _get_primary_entity(self, data_models: Dict, microservice_name: str = None) -> str:
        """Determine the primary entity name from data models or microservice name"""
        
        # Try to get from data models entities
        entities = data_models.get('entities', [])
        if entities:
            # Check if it's a list or dict
            if isinstance(entities, list) and len(entities) > 0:
                # Get first entity from list
                first_entity = entities[0].get('name', '') if isinstance(entities[0], dict) else str(entities[0])
            elif isinstance(entities, dict):
                # Get first entity from dict keys
                first_entity = list(entities.keys())[0]
            else:
                first_entity = ''
            
            if first_entity:
                return first_entity.lower()
        
        # Try to infer from microservice name
        if microservice_name:
            # Remove common words and use first meaningful word
            name_lower = microservice_name.lower()
            for word in ['management', 'apis', 'api', 'service', 'system']:
                name_lower = name_lower.replace(word, '').strip()
            
            # Get first word
            words = name_lower.split()
            if words:
                return words[0]
        
        # Default fallback
        return "item"
    
    async def _generate_main_app(self, base_path: Path, design_data: Dict, routes: list = None, primary_entity: str = "item", microservice_name: str = None) -> str:
        """Generate main FastAPI application"""
        
        # Determine router import name
        route_file_name = f"{primary_entity}_routes"
        router_var_name = f"{primary_entity}_router"
        
        # Use provided microservice name or fallback
        service_title = microservice_name or "My FastAPI Microservice"
        service_description = f"REST API for {service_title}" if microservice_name else "This is a FastAPI microservice"
        
        system_prompt = f"""You are a Senior Python Developer specializing in FastAPI microservices.
Generate a production-ready main.py file with:

1. FastAPI application initialization with proper title, description, version
2. CORS middleware (NO HTTPSRedirectMiddleware for local dev)
3. Logging configuration
4. Database connection management
5. Health check endpoint
6. Metrics endpoint  
7. Error handlers
8. IMPORTANT: Use APIRouter from separate route files and include with app.include_router()
9. Application lifecycle events (startup/shutdown)
10. Root endpoint with API info

CRITICAL REQUIREMENTS:
- DO NOT use HTTPSRedirectMiddleware (breaks local dev)
- Import routers using: from src.api.{route_file_name} import router as {router_var_name}
- Include routers using: app.include_router({router_var_name})
- Keep it simple and working for local development
- Use this EXACT title: "{service_title}"
- Use this EXACT description: "{service_description}"

Follow MSIL design principles for production but prioritize working code.
Output clean, type-hinted Python code with docstrings."""
        
        user_prompt = f"""Generate main.py for a FastAPI microservice.
Make sure it:
1. Creates FastAPI app with:
   - title="{service_title}"
   - description="{service_description}"
   - version="1.0.0"
   - docs_url="/docs"
2. Adds CORS middleware only (NO HTTPS redirect)
3. Includes health and metrics endpoints
4. Imports and includes the router from src.api.{route_file_name} as {router_var_name}
5. Has a root endpoint showing API info
6. Is ready to run immediately with uvicorn

IMPORTANT: Use the EXACT title and description provided above!"""
        
        code = await self._call_llm(system_prompt, user_prompt)
        
        # Clean up and extract code
        code = self._extract_code(code, "python")
        
        # Write to file
        main_file = base_path / "src" / "main.py"
        main_file.write_text(code, encoding='utf-8')
        
        return str(main_file)
    
    async def _generate_routes(self, base_path: Path, openapi_spec: str, primary_entity: str = "item", data_models: Dict = None) -> list:
        """Generate API route handlers"""
        
        system_prompt = """You are a FastAPI Expert.
Generate API route handlers using APIRouter (NOT FastAPI app) with:

1. CRITICAL: Use APIRouter, not FastAPI() 
   - router = APIRouter(prefix="/api/v1", tags=["resource_name"])
2. Proper HTTP methods (GET, POST, PUT, DELETE)
3. Path and query parameters with proper validation
4. Pydantic models with examples in Field()
5. In-memory database (dict) for demo purposes
6. Working CRUD operations that actually store/retrieve data
7. CRITICAL: NEVER EVER use Depends(...) or Depends(Ellipsis) - this BREAKS FastAPI!
8. For auth demo, create a simple function WITHOUT Depends:
   
   CORRECT WAY (Use this pattern):
   ```python
   # Simple function - no Depends needed
   def get_current_user():
       '''Demo auth - returns dummy user'''
       return {"username": "demo_user", "user_id": "demo-123"}
   
   # In route handler - call it directly
   @router.post("/items")
   def create_item(item: ItemCreate):
       current_user = get_current_user()  # Just call it!
       # use current_user...
   ```
   
   WRONG WAY (DO NOT USE):
   ```python
   # This BREAKS - NEVER do this!
   def get_current_user(token: str = Depends(...)):  # WRONG!
       return {"username": "admin"}
   
   @router.post("/items")
   def create_item(item: ItemCreate, user: dict = Depends(get_current_user)):  # WRONG!
       pass
   ```

9. Comprehensive docstrings
10. Proper error handling with HTTPException
11. Additional stats/summary endpoints
12. IMPORTANT: All route paths should be like /items, /items/{id}, not just / or /{id}
13. Use specific paths like /items/summary/stats to avoid conflicts

CRITICAL RULES:
- Must use APIRouter so it can be included in main.py
- NEVER NEVER use Depends(...) with Ellipsis - this causes TypeError!
- NEVER use Depends() at all in demo code - just call functions directly
- If you need user context, call get_current_user() inside the function body
- Make it fully functional with in-memory storage for immediate demo
- All routes must have full paths like /customers, /customers/{id}

Output clean, type-hinted Python code that runs without errors."""
        
        # Get entity details for better routes
        entities_info = ""
        if data_models and 'entities' in data_models:
            entities = data_models['entities']
            
            # Handle both list and dict formats
            if isinstance(entities, dict):
                entities_info = f"\nData Model Entities: {list(entities.keys())}\n"
                for entity_name, entity_data in list(entities.items())[:3]:  # First 3 entities
                    attrs = entity_data.get('attributes', {})
                    entities_info += f"\n{entity_name} attributes: {list(attrs.keys())}\n"
            elif isinstance(entities, list):
                entity_names = [e.get('name', str(e)) if isinstance(e, dict) else str(e) for e in entities]
                entities_info = f"\nData Model Entities: {entity_names}\n"
                for entity in entities[:3]:  # First 3 entities
                    if isinstance(entity, dict):
                        entity_name = entity.get('name', 'Unknown')
                        attrs = entity.get('attributes', [])
                        if isinstance(attrs, list):
                            attr_names = [a.get('name', str(a)) if isinstance(a, dict) else str(a) for a in attrs]
                        elif isinstance(attrs, dict):
                            attr_names = list(attrs.keys())
                        else:
                            attr_names = []
                        entities_info += f"\n{entity_name} attributes: {attr_names}\n"
        
        user_prompt = f"""Generate API routes based on this OpenAPI spec:

{openapi_spec[:1500]}...
{entities_info}

Primary entity: {primary_entity}

Create a file named {primary_entity}_routes.py with:
- APIRouter instance (router = APIRouter(prefix="/api/v1", tags=["{primary_entity}s"]))
- Complete CRUD operations with in-memory storage
- Pagination, filtering, sorting
- Pydantic models based on the entities with realistic examples in Field()
- Extra endpoints like stats/summary/reports as appropriate
- Full docstrings for Swagger UI

IMPORTANT: 
- DO NOT use Depends(...) or Depends(Ellipsis) - this causes TypeError!
- If you need auth demo, create: def get_current_user(): return {{"username": "demo"}}
- Call it directly in handlers without Depends()
- Use proper route paths like /{primary_entity}s, /{primary_entity}s/{{id}}, etc.

Make sure data persists during the session in a module-level dict.
Use realistic field names and examples based on the entity type.
Generate working, runnable code without any placeholders or ellipsis!
"""
        
        code = await self._call_llm(system_prompt, user_prompt)
        code = self._extract_code(code, "python")
        
        # Write to file with proper naming
        route_filename = f"{primary_entity}_routes.py"
        routes_file = base_path / "src" / "api" / route_filename
        routes_file.write_text(code, encoding='utf-8')
        
        return [str(routes_file)]
    
    async def _generate_models(self, base_path: Path, data_models: Dict) -> list:
        """Generate SQLAlchemy models"""
        
        system_prompt = """You are a Database Expert specializing in SQLAlchemy.
Generate SQLAlchemy ORM models with:

1. Proper table definitions
2. Column types and constraints
3. Relationships (one-to-many, many-to-many)
4. Indexes for performance
5. Audit fields (created_at, updated_at)
6. Soft delete support
7. UUID primary keys
8. Foreign key constraints

Output clean Python code following SQLAlchemy best practices."""
        
        user_prompt = f"""Generate SQLAlchemy models for:

Data Models: {data_models}

Include common audit fields and proper relationships."""
        
        code = await self._call_llm(system_prompt, user_prompt)
        code = self._extract_code(code, "python")
        
        # Write to file
        models_file = base_path / "src" / "models" / "models.py"
        models_file.write_text(code, encoding='utf-8')
        
        return [str(models_file)]
    
    async def _generate_services(self, base_path: Path, data_models: Dict) -> list:
        """Generate business logic services"""
        
        service_code = '''"""
Business Logic Services
=======================
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from models.models import *
from schemas.schemas import *

class BaseService:
    """Base service class with common operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(self, skip: int = 0, limit: int = 100):
        """Get all records with pagination"""
        pass
    
    def get_by_id(self, id: str):
        """Get record by ID"""
        pass
    
    def create(self, obj_in):
        """Create new record"""
        pass
    
    def update(self, id: str, obj_in):
        """Update existing record"""
        pass
    
    def delete(self, id: str):
        """Delete record"""
        pass
'''
        
        service_file = base_path / "src" / "services" / "service.py"
        service_file.write_text(service_code, encoding='utf-8')
        
        return [str(service_file)]
    
    async def _generate_db_config(self, base_path: Path) -> str:
        """Generate database configuration"""
        
        db_code = '''"""
Database Configuration
=====================
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config.settings import settings

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Database session dependency"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
'''
        
        db_file = base_path / "src" / "config" / "database.py"
        db_file.write_text(db_code, encoding='utf-8')
        
        return str(db_file)
    
    async def _generate_configs(self, base_path: Path) -> list:
        """Generate configuration files"""
        
        # requirements.txt
        requirements = """fastapi==0.110.0
uvicorn[standard]==0.27.1
sqlalchemy==2.0.27
pydantic==2.6.1
pydantic-settings==2.1.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.9
psycopg2-binary==2.9.9
redis==5.0.1
prometheus-client==0.20.0
loguru==0.7.2
"""
        
        req_file = base_path / "requirements.txt"
        req_file.write_text(requirements, encoding='utf-8')
        
        # .env.example
        env_example = """DATABASE_URL=postgresql://user:password@localhost:5432/dbname
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
"""
        
        env_file = base_path / ".env.example"
        env_file.write_text(env_example, encoding='utf-8')
        
        return [str(req_file), str(env_file)]
    
    async def _generate_docker_files(self, base_path: Path) -> list:
        """Generate Docker configuration"""
        
        dockerfile = """FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
"""
        
        docker_file = base_path / "Dockerfile"
        docker_file.write_text(dockerfile, encoding='utf-8')
        
        docker_compose = """version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/microservice
    depends_on:
      - db
      - redis
  
  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_DB=microservice
      - POSTGRES_PASSWORD=postgres
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  redis:
    image: redis:7-alpine
    
volumes:
  postgres_data:
"""
        
        compose_file = base_path / "docker-compose.yml"
        compose_file.write_text(docker_compose, encoding='utf-8')
        
        return [str(docker_file), str(compose_file)]
    
    def _extract_code(self, text: str, language: str = "python") -> str:
        """Extract code from markdown code blocks"""
        if f"```{language}" in text:
            start = text.find(f"```{language}") + len(f"```{language}")
            end = text.find("```", start)
            return text[start:end].strip()
        elif "```" in text:
            start = text.find("```") + 3
            end = text.find("```", start)
            return text[start:end].strip()
        return text.strip()
    
    def _get_generated_files(self, base_path: Path) -> list:
        """Get list of all generated files"""
        return [str(f.relative_to(base_path)) for f in base_path.rglob("*") if f.is_file()]
