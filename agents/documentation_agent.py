"""
Documentation Agent
==================
Generates comprehensive documentation for microservices
"""

from typing import Dict, Any
from pathlib import Path
from agents.base_agent import BaseAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class DocumentationAgent(BaseAgent):
    """
    Agent responsible for documentation generation
    """
    
    def __init__(self):
        super().__init__(
            name="Documentation Agent",
            description="Generate comprehensive documentation"
        )
    
    async def _execute_task(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate documentation"""
        logger.info("Generating documentation...")
        
        requirements = input_data.get('requirements', {})
        design = input_data.get('design', {})
        code = input_data.get('code', {})
        
        output_path = Path(code.get('data', {}).get('output_path', './output/microservice'))
        docs_dir = output_path / "docs"
        docs_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate README
        readme = await self._generate_readme(output_path, requirements, design, code)
        
        # Generate API documentation
        api_docs = await self._generate_api_docs(docs_dir, design)
        
        # Generate architecture documentation
        arch_docs = await self._generate_architecture_docs(docs_dir, design)
        
        # Generate deployment guide
        deploy_docs = await self._generate_deployment_guide(docs_dir)
        
        return {
            "readme": readme,
            "api_docs": api_docs,
            "architecture_docs": arch_docs,
            "deployment_guide": deploy_docs
        }
    
    async def _generate_readme(
        self,
        base_path: Path,
        requirements: Dict,
        design: Dict,
        code: Dict
    ) -> str:
        """Generate README.md"""
        
        microservice_name = requirements.get('data', {}).get('microservice', {}).get('name', 'Microservice')
        description = requirements.get('data', {}).get('microservice', {}).get('description', '')
        
        readme_content = f'''# {microservice_name}

## Overview
{description}

## Features
- ✅ RESTful API with OpenAPI specification
- ✅ OAuth2/JWT authentication
- ✅ PostgreSQL database with SQLAlchemy ORM
- ✅ Redis caching
- ✅ Comprehensive test coverage
- ✅ Docker containerization
- ✅ Kubernetes deployment
- ✅ Prometheus metrics
- ✅ Structured logging
- ✅ Distributed tracing
- ✅ CI/CD pipeline

## Technology Stack
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Container**: Docker
- **Orchestration**: Kubernetes
- **CI/CD**: Jenkins/GitHub Actions
- **Monitoring**: Prometheus + Grafana
- **Tracing**: Jaeger
- **Logging**: ELK Stack

## Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- PostgreSQL 15
- Redis 7

### Installation

```bash
# Clone repository
git clone <repository-url>
cd {microservice_name.lower().replace(' ', '-')}

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head
```

### Running Locally

```bash
# Start dependencies with Docker Compose
docker-compose up -d db redis

# Run application
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Access the application:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Metrics**: http://localhost:8000/metrics

### Running with Docker

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f app
```

## API Documentation

Complete API documentation is available at `/docs` (Swagger UI) and `/redoc` (ReDoc).

See [docs/api.md](docs/api.md) for detailed API reference.

## Architecture

See [docs/architecture.md](docs/architecture.md) for architectural overview.

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test types
pytest tests/unit/
pytest tests/integration/
pytest tests/api/
```

### Code Quality

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint
pylint src/

# Type check
mypy src/
```

### Security Scan

```bash
# Scan for vulnerabilities
bandit -r src/

# Check dependencies
safety check
```

## Deployment

See [docs/deployment.md](docs/deployment.md) for deployment guide.

### Kubernetes Deployment

```bash
# Apply manifests
kubectl apply -f k8s/

# Check status
kubectl get pods -n <namespace>

# View logs
kubectl logs -f <pod-name> -n <namespace>
```

### Helm Deployment

```bash
# Install with Helm
helm install {microservice_name.lower()} helm/microservice/

# Upgrade
helm upgrade {microservice_name.lower()} helm/microservice/
```

## Monitoring

- **Metrics**: Prometheus metrics at `/metrics`
- **Grafana**: Dashboard available at grafana.msil.com
- **Tracing**: Jaeger UI at jaeger.msil.com
- **Logs**: Kibana at kibana.msil.com

## Security

- OAuth2 authentication required
- JWT token validation
- Rate limiting enabled
- HTTPS only in production
- Security headers configured
- WAF enabled

## Contributing

1. Create feature branch: `git checkout -b feature/my-feature`
2. Commit changes: `git commit -am 'Add feature'`
3. Push branch: `git push origin feature/my-feature`
4. Create Pull Request

## License

Proprietary - Maruti Suzuki India Limited

## Support

For support, contact: digital-transformation@marutisuzuki.com
'''
        
        readme_file = base_path / "README.md"
        readme_file.write_text(readme_content, encoding='utf-8')
        
        return str(readme_file)
    
    async def _generate_api_docs(self, docs_dir: Path, design: Dict) -> str:
        """Generate API documentation"""
        
        api_docs = '''# API Documentation

## Authentication

All API endpoints require authentication using OAuth2/JWT tokens.

### Getting Access Token

```bash
POST /auth/token
Content-Type: application/x-www-form-urlencoded

username=user@example.com&password=secret&grant_type=password
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

Use the token in subsequent requests:
```bash
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

## Endpoints

### Health Check

```http
GET /health
```

Returns service health status.

### Metrics

```http
GET /metrics
```

Returns Prometheus metrics.

## Error Responses

All errors follow this format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable message",
    "details": {}
  }
}
```

Common error codes:
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `429` - Too Many Requests
- `500` - Internal Server Error

## Rate Limiting

- Rate limit: 1000 requests per minute per IP
- Headers: `X-RateLimit-Limit`, `X-RateLimit-Remaining`

## Pagination

List endpoints support pagination:

```http
GET /api/v1/resource?skip=0&limit=100
```

Response includes pagination metadata:

```json
{
  "items": [...],
  "total": 1000,
  "skip": 0,
  "limit": 100
}
```
'''
        
        api_file = docs_dir / "api.md"
        api_file.write_text(api_docs, encoding='utf-8')
        
        return str(api_file)
    
    async def _generate_architecture_docs(self, docs_dir: Path, design: Dict) -> str:
        """Generate architecture documentation"""
        
        arch_docs = '''# Architecture Documentation

## System Overview

This microservice follows MSIL's design principles and best practices.

## Architecture Principles

1. **Single Responsibility**: Each service has one clear purpose
2. **API-First Design**: API contracts defined before implementation
3. **Loose Coupling**: Services are independently deployable
4. **High Cohesion**: Related functionality grouped together
5. **Statelessness**: No server-side session state
6. **Resilience**: Circuit breakers, retries, timeouts
7. **Observability**: Comprehensive logging and monitoring

## Components

### API Layer
- FastAPI framework
- OpenAPI specification
- Request/response validation
- Authentication/authorization

### Business Logic Layer
- Service classes
- Business rules
- Data transformations

### Data Layer
- SQLAlchemy ORM
- PostgreSQL database
- Redis cache
- Database migrations

### Infrastructure
- Docker containers
- Kubernetes orchestration
- Service mesh
- Load balancing

## Data Flow

1. Client sends HTTP request
2. API Gateway routes to service
3. Authentication middleware validates token
4. Request reaches API endpoint
5. Service layer processes business logic
6. Data layer interacts with database
7. Response returned to client

## Security Architecture

- OAuth2/JWT authentication
- Role-based access control (RBAC)
- TLS/HTTPS encryption
- API rate limiting
- WAF protection
- Security headers

## Deployment Architecture

- Multi-region deployment
- Auto-scaling based on load
- Blue-green deployments
- Health checks and readiness probes
- Centralized logging and monitoring
'''
        
        arch_file = docs_dir / "architecture.md"
        arch_file.write_text(arch_docs, encoding='utf-8')
        
        return str(arch_file)
    
    async def _generate_deployment_guide(self, docs_dir: Path) -> str:
        """Generate deployment guide"""
        
        deploy_guide = '''# Deployment Guide

## Prerequisites

- Kubernetes cluster (1.24+)
- kubectl configured
- Helm 3.x
- Docker registry access
- Database credentials
- SSL certificates

## Environment Configuration

### Development
- URL: dev-api.msil.com
- Namespace: dev
- Replicas: 1
- Resources: Minimal

### Staging
- URL: staging-api.msil.com
- Namespace: staging
- Replicas: 2
- Resources: Medium

### Production
- URL: api.msil.com
- Namespace: prod
- Replicas: 3+
- Resources: High
- Auto-scaling: Enabled

## Deployment Steps

### 1. Build Docker Image

```bash
docker build -t docker.msil.com/microservice:v1.0.0 .
docker push docker.msil.com/microservice:v1.0.0
```

### 2. Create Secrets

```bash
kubectl create secret generic db-credentials \\
  --from-literal=url=postgresql://... \\
  --namespace=prod
```

### 3. Deploy with Kubectl

```bash
kubectl apply -f k8s/prod/ --namespace=prod
```

### 4. Deploy with Helm

```bash
helm install microservice helm/microservice/ \\
  --namespace=prod \\
  --set image.tag=v1.0.0
```

### 5. Verify Deployment

```bash
kubectl get pods -n prod
kubectl logs -f <pod-name> -n prod
```

## Rolling Update

```bash
kubectl set image deployment/microservice \\
  microservice=docker.msil.com/microservice:v1.0.1 \\
  --namespace=prod
```

## Rollback

```bash
kubectl rollout undo deployment/microservice --namespace=prod
```

## Scaling

### Manual Scaling
```bash
kubectl scale deployment/microservice --replicas=5 --namespace=prod
```

### Auto-scaling
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: microservice
spec:
  minReplicas: 3
  maxReplicas: 10
  targetCPUUtilizationPercentage: 80
```

## Monitoring

- Prometheus: prometheus.msil.com
- Grafana: grafana.msil.com
- Jaeger: jaeger.msil.com
- Kibana: kibana.msil.com

## Troubleshooting

### Pod not starting
```bash
kubectl describe pod <pod-name> -n prod
kubectl logs <pod-name> -n prod
```

### High memory usage
```bash
kubectl top pods -n prod
```

### Database connection issues
```bash
kubectl exec -it <pod-name> -n prod -- env | grep DATABASE
```
'''
        
        deploy_file = docs_dir / "deployment.md"
        deploy_file.write_text(deploy_guide, encoding='utf-8')
        
        return str(deploy_file)
