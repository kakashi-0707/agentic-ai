"""
Testing Agent
=============
Generates comprehensive test suites for microservices
"""

from typing import Dict, Any
from pathlib import Path
from agents.base_agent import BaseAgent
from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)


class TestingAgent(BaseAgent):
    """
    Agent responsible for generating test suites
    """
    
    def __init__(self):
        super().__init__(
            name="Testing Agent",
            description="Generate comprehensive test suites"
        )
    
    async def _execute_task(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate test suites"""
        logger.info("Generating test suites...")
        
        code_data = input_data.get('data', {})
        output_path = Path(code_data.get('output_path', './output/microservice'))
        
        # Generate unit tests
        unit_tests = await self._generate_unit_tests(output_path, code_data)
        
        # Generate integration tests
        integration_tests = await self._generate_integration_tests(output_path, code_data)
        
        # Generate API tests
        api_tests = await self._generate_api_tests(output_path, code_data)
        
        # Generate test configuration
        test_config = await self._generate_test_config(output_path)
        
        return {
            "unit_tests": unit_tests,
            "integration_tests": integration_tests,
            "api_tests": api_tests,
            "test_config": test_config,
            "coverage_threshold": settings.TEST_COVERAGE_THRESHOLD
        }
    
    async def _generate_unit_tests(self, base_path: Path, code_data: Dict) -> list:
        """Generate unit tests"""
        
        test_code = '''"""
Unit Tests
==========
"""

import pytest
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient
from src.main import app
from src.services.service import BaseService

client = TestClient(app)


class TestHealthEndpoint:
    """Test health check endpoint"""
    
    def test_health_check(self):
        """Test that health check returns 200"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestBaseService:
    """Test base service operations"""
    
    @pytest.fixture
    def service(self):
        """Create service instance"""
        return BaseService(db=Mock())
    
    def test_get_all(self, service):
        """Test get all records"""
        service.db.query.return_value.offset.return_value.limit.return_value.all.return_value = []
        result = service.get_all()
        assert isinstance(result, list)
    
    def test_get_by_id(self, service):
        """Test get by ID"""
        service.db.query.return_value.filter.return_value.first.return_value = None
        result = service.get_by_id("test-id")
        assert result is None
'''
        
        test_file = base_path / "tests" / "unit" / "test_services.py"
        test_file.write_text(test_code, encoding='utf-8')
        
        return [str(test_file)]
    
    async def _generate_integration_tests(self, base_path: Path, code_data: Dict) -> list:
        """Generate integration tests"""
        
        test_code = '''"""
Integration Tests
================
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config.database import Base
from src.models.models import *

# Test database
TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def test_db():
    """Create test database"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


class TestDatabaseIntegration:
    """Test database operations"""
    
    def test_create_record(self, test_db):
        """Test creating a record"""
        # Add test implementation
        pass
    
    def test_query_record(self, test_db):
        """Test querying records"""
        # Add test implementation
        pass
'''
        
        test_file = base_path / "tests" / "integration" / "test_database.py"
        test_file.write_text(test_code, encoding='utf-8')
        
        return [str(test_file)]
    
    async def _generate_api_tests(self, base_path: Path, code_data: Dict) -> list:
        """Generate API tests"""
        
        test_code = '''"""
API Tests
=========
"""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


class TestAPIEndpoints:
    """Test API endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code in [200, 404]
    
    def test_health_endpoint(self):
        """Test health endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
    
    def test_metrics_endpoint(self):
        """Test metrics endpoint"""
        response = client.get("/metrics")
        assert response.status_code in [200, 404]
    
    def test_api_documentation(self):
        """Test OpenAPI documentation"""
        response = client.get("/docs")
        assert response.status_code == 200
    
    def test_authentication_required(self):
        """Test authentication is required"""
        response = client.get("/api/v1/protected")
        assert response.status_code in [401, 404]
'''
        
        test_file = base_path / "tests" / "api" / "test_api.py"
        test_file.write_text(test_code, encoding='utf-8')
        
        return [str(test_file)]
    
    async def _generate_test_config(self, base_path: Path) -> str:
        """Generate pytest configuration"""
        
        pytest_ini = f'''[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    --verbose
    --strict-markers
    --tb=short
    --cov=src
    --cov-report=html
    --cov-report=term-missing
    --cov-fail-under={settings.TEST_COVERAGE_THRESHOLD}
markers =
    unit: Unit tests
    integration: Integration tests
    api: API tests
    slow: Slow running tests
'''
        
        config_file = base_path / "pytest.ini"
        config_file.write_text(pytest_ini, encoding='utf-8')
        
        return str(config_file)
