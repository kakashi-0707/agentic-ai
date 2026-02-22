"""
Observability Agent
==================
Sets up logging, monitoring, tracing, and alerting infrastructure
"""

from typing import Dict, Any
from pathlib import Path
from agents.base_agent import BaseAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class ObservabilityAgent(BaseAgent):
    """
    Agent responsible for observability setup
    """
    
    def __init__(self):
        super().__init__(
            name="Observability Agent",
            description="Setup logging, monitoring, and tracing"
        )
    
    async def _execute_task(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Setup observability infrastructure"""
        logger.info("Setting up observability...")
        
        code_data = input_data.get('data', {})
        output_path = Path(code_data.get('output_path', './output/microservice'))
        
        # Setup logging
        logging_config = await self._setup_logging(output_path)
        
        # Setup metrics
        metrics_config = await self._setup_metrics(output_path)
        
        # Setup tracing
        tracing_config = await self._setup_tracing(output_path)
        
        # Setup alerting
        alerting_config = await self._setup_alerting(output_path)
        
        return {
            "logging": logging_config,
            "metrics": metrics_config,
            "tracing": tracing_config,
            "alerting": alerting_config
        }
    
    async def _setup_logging(self, base_path: Path) -> Dict[str, Any]:
        """Setup structured logging"""
        
        logging_code = '''"""
Logging Configuration
====================
Structured logging with correlation IDs and context
"""

import logging
import sys
from loguru import logger
import json
from datetime import datetime


class StructuredLogger:
    """Structured logger with context"""
    
    def __init__(self):
        # Remove default handlers
        logger.remove()
        
        # Add custom handler
        logger.add(
            sys.stdout,
            format=self._format_log,
            level="INFO",
            serialize=True
        )
        
        # Add file handler
        logger.add(
            "logs/app.log",
            rotation="500 MB",
            retention="30 days",
            compression="zip",
            format=self._format_log,
            level="INFO",
            serialize=True
        )
    
    def _format_log(self, record):
        """Format log as structured JSON"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record["level"].name,
            "message": record["message"],
            "module": record["module"],
            "function": record["function"],
            "line": record["line"]
        }
        
        # Add extra context
        if record["extra"]:
            log_entry["context"] = record["extra"]
        
        return json.dumps(log_entry) + "\\n"
    
    def log_request(self, request_id, method, path, status_code, duration_ms):
        """Log HTTP request"""
        logger.bind(
            request_id=request_id,
            method=method,
            path=path,
            status_code=status_code,
            duration_ms=duration_ms
        ).info(f"HTTP {method} {path} - {status_code} ({duration_ms}ms)")
    
    def log_error(self, error, context=None):
        """Log error with context"""
        logger.bind(
            error_type=type(error).__name__,
            error_message=str(error),
            context=context or {}
        ).error(f"Error: {str(error)}")


# Global logger instance
app_logger = StructuredLogger()
'''
        
        log_file = base_path / "src" / "utils" / "logging.py"
        log_file.parent.mkdir(parents=True, exist_ok=True)
        log_file.write_text(logging_code, encoding='utf-8')
        
        return {"logging_module": str(log_file)}
    
    async def _setup_metrics(self, base_path: Path) -> Dict[str, Any]:
        """Setup Prometheus metrics"""
        
        metrics_code = '''"""
Metrics Configuration
====================
Prometheus metrics for monitoring
"""

from prometheus_client import Counter, Histogram, Gauge, generate_latest
from fastapi import FastAPI
from fastapi.responses import Response
import time

# Request metrics
request_count = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

# Business metrics
active_users = Gauge('active_users', 'Number of active users')
db_connections = Gauge('db_connections', 'Number of DB connections')

# Error metrics
error_count = Counter(
    'errors_total',
    'Total errors',
    ['error_type']
)


class MetricsMiddleware:
    """Middleware to collect metrics"""
    
    async def __call__(self, request, call_next):
        start_time = time.time()
        
        response = await call_next(request)
        
        duration = time.time() - start_time
        
        # Record metrics
        request_count.labels(
            method=request.method,
            endpoint=request.url.path,
            status=response.status_code
        ).inc()
        
        request_duration.labels(
            method=request.method,
            endpoint=request.url.path
        ).observe(duration)
        
        return response


def setup_metrics(app: FastAPI):
    """Setup metrics endpoint"""
    
    @app.get("/metrics")
    async def metrics():
        """Prometheus metrics endpoint"""
        return Response(
            content=generate_latest(),
            media_type="text/plain"
        )
    
    # Add middleware
    app.add_middleware(MetricsMiddleware)
'''
        
        metrics_file = base_path / "src" / "utils" / "metrics.py"
        metrics_file.write_text(metrics_code, encoding='utf-8')
        
        # Grafana dashboard
        dashboard = '''{
  "dashboard": {
    "title": "Microservice Dashboard",
    "panels": [
      {
        "title": "Request Rate",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])"
          }
        ]
      },
      {
        "title": "Error Rate",
        "targets": [
          {
            "expr": "rate(errors_total[5m])"
          }
        ]
      },
      {
        "title": "Response Time",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, http_request_duration_seconds)"
          }
        ]
      }
    ]
  }
}
'''
        
        grafana_dir = base_path / "observability" / "grafana"
        grafana_dir.mkdir(parents=True, exist_ok=True)
        (grafana_dir / "dashboard.json").write_text(dashboard, encoding='utf-8')
        
        return {
            "metrics_module": str(metrics_file),
            "grafana_dashboard": str(grafana_dir / "dashboard.json")
        }
    
    async def _setup_tracing(self, base_path: Path) -> Dict[str, Any]:
        """Setup distributed tracing"""
        
        tracing_code = '''"""
Distributed Tracing
==================
OpenTelemetry tracing configuration
"""

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from fastapi import FastAPI


def setup_tracing(app: FastAPI):
    """Setup distributed tracing"""
    
    # Create tracer provider
    trace.set_tracer_provider(TracerProvider())
    
    # Configure Jaeger exporter
    jaeger_exporter = JaegerExporter(
        agent_host_name="localhost",
        agent_port=6831,
    )
    
    # Add span processor
    trace.get_tracer_provider().add_span_processor(
        BatchSpanProcessor(jaeger_exporter)
    )
    
    # Instrument FastAPI
    FastAPIInstrumentor.instrument_app(app)


def get_tracer():
    """Get tracer instance"""
    return trace.get_tracer(__name__)


def trace_operation(operation_name):
    """Decorator for tracing operations"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            tracer = get_tracer()
            with tracer.start_as_current_span(operation_name):
                return await func(*args, **kwargs)
        return wrapper
    return decorator
'''
        
        tracing_file = base_path / "src" / "utils" / "tracing.py"
        tracing_file.write_text(tracing_code, encoding='utf-8')
        
        return {"tracing_module": str(tracing_file)}
    
    async def _setup_alerting(self, base_path: Path) -> Dict[str, Any]:
        """Setup alerting rules"""
        
        alert_rules = '''groups:
  - name: microservice_alerts
    interval: 30s
    rules:
      - alert: HighErrorRate
        expr: rate(errors_total[5m]) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value }} errors/sec"
      
      - alert: HighResponseTime
        expr: histogram_quantile(0.95, http_request_duration_seconds) > 1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High response time detected"
          description: "95th percentile response time is {{ $value }}s"
      
      - alert: ServiceDown
        expr: up{job="microservice"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Service is down"
          description: "Microservice is not responding"
'''
        
        alerts_dir = base_path / "observability" / "prometheus"
        alerts_dir.mkdir(parents=True, exist_ok=True)
        (alerts_dir / "alerts.yml").write_text(alert_rules, encoding='utf-8')
        
        return {"alert_rules": str(alerts_dir / "alerts.yml")}
