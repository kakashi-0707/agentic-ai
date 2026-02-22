"""
Configuration Settings for MSIL Agentic AI Workbench
====================================================
Centralized configuration management using Pydantic Settings
"""

from pathlib import Path
from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings with validation"""
    
    # ==================== Base Configuration ====================
    WORKBENCH_ENV: str = Field(default="development", description="Environment")
    WORKBENCH_HOST: str = Field(default="0.0.0.0", description="Host address")
    WORKBENCH_PORT: int = Field(default=8000, description="Port number")
    DEBUG_MODE: bool = Field(default=True, description="Debug mode")
    
    # ==================== LLM Configuration ====================
    OPENAI_API_KEY: Optional[str] = Field(default=None, description="OpenAI API key")
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None, description="Anthropic API key")
    
    # Azure OpenAI Configuration
    AZURE_OPENAI_ENDPOINT: Optional[str] = Field(default=None, description="Azure OpenAI endpoint")
    AZURE_OPENAI_API_KEY: Optional[str] = Field(default=None, description="Azure OpenAI key")
    AZURE_OPENAI_API_VERSION: Optional[str] = Field(default="2024-05-01-preview", description="Azure OpenAI API version")
    AZURE_OPENAI_DEPLOYMENT_NAME: Optional[str] = Field(default=None, description="Azure OpenAI deployment name")
    
    PRIMARY_LLM_PROVIDER: str = Field(default="openai", description="Primary LLM provider")
    LLM_MODEL: str = Field(default="gpt-4o-mini", description="LLM model name")
    LLM_TEMPERATURE: float = Field(default=0.3, ge=0.0, le=2.0, description="LLM temperature")
    LLM_MAX_TOKENS: int = Field(default=4096, ge=1, description="Max tokens")
    
    # ==================== Database Configuration ====================
    POSTGRES_HOST: str = Field(default="localhost", description="PostgreSQL host")
    POSTGRES_PORT: int = Field(default=5432, description="PostgreSQL port")
    POSTGRES_DB: str = Field(default="msil_workbench", description="PostgreSQL database")
    POSTGRES_USER: str = Field(default="msil_admin", description="PostgreSQL user")
    POSTGRES_PASSWORD: str = Field(default="password", description="PostgreSQL password")
    
    MONGODB_URI: str = Field(default="mongodb://localhost:27017", description="MongoDB URI")
    MONGODB_DB: str = Field(default="msil_artifacts", description="MongoDB database")
    
    REDIS_HOST: str = Field(default="localhost", description="Redis host")
    REDIS_PORT: int = Field(default=6379, description="Redis port")
    REDIS_PASSWORD: Optional[str] = Field(default=None, description="Redis password")
    REDIS_DB: int = Field(default=0, description="Redis database")
    
    # ==================== Security Configuration ====================
    JWT_SECRET_KEY: str = Field(default="dev_secret_key_change_in_production", description="JWT secret")
    JWT_ALGORITHM: str = Field(default="HS256", description="JWT algorithm")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, description="Access token expiry")
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, description="Refresh token expiry")
    
    ENCRYPTION_KEY: Optional[str] = Field(default=None, description="Encryption key")
    
    # ==================== HITL Configuration ====================
    HITL_ENABLED: bool = Field(default=True, description="Enable HITL")
    HITL_APPROVAL_TIMEOUT_SECONDS: int = Field(default=300, description="Approval timeout")
    HITL_AUTO_APPROVE_LOW_RISK: bool = Field(default=False, description="Auto-approve low risk")
    
    REQUIRE_APPROVAL_CODE_GEN: bool = Field(default=True, description="Require code gen approval")
    REQUIRE_APPROVAL_DEPLOYMENT: bool = Field(default=True, description="Require deployment approval")
    REQUIRE_APPROVAL_SECURITY_OVERRIDE: bool = Field(default=True, description="Require security override")
    
    # ==================== Agent Configuration ====================
    MAX_CONCURRENT_AGENTS: int = Field(default=5, ge=1, description="Max concurrent agents")
    AGENT_TIMEOUT_SECONDS: int = Field(default=600, ge=10, description="Agent timeout")
    AGENT_RETRY_ATTEMPTS: int = Field(default=3, ge=0, description="Retry attempts")
    
    REQUIREMENTS_AGENT_ENABLED: bool = Field(default=True)
    DESIGN_AGENT_ENABLED: bool = Field(default=True)
    CODE_GEN_AGENT_ENABLED: bool = Field(default=True)
    TESTING_AGENT_ENABLED: bool = Field(default=True)
    SECURITY_AGENT_ENABLED: bool = Field(default=True)
    DEVOPS_AGENT_ENABLED: bool = Field(default=True)
    OBSERVABILITY_AGENT_ENABLED: bool = Field(default=True)
    DOCUMENTATION_AGENT_ENABLED: bool = Field(default=True)
    
    # ==================== Code Generation ====================
    OUTPUT_BASE_PATH: str = Field(default="./output", description="Output base path")
    TEMPLATE_PATH: str = Field(default="./templates", description="Template path")
    CODE_STYLE: str = Field(default="pep8", description="Code style")
    AUTO_FORMAT_CODE: bool = Field(default=True, description="Auto format code")
    GENERATE_TESTS: bool = Field(default=True, description="Generate tests")
    TEST_COVERAGE_THRESHOLD: int = Field(default=80, ge=0, le=100, description="Coverage threshold")
    
    # ==================== Security Policies ====================
    SECURITY_SCAN_ENABLED: bool = Field(default=True, description="Enable security scan")
    OWASP_COMPLIANCE_CHECK: bool = Field(default=True, description="OWASP compliance")
    SOC_COMPLIANCE_CHECK: bool = Field(default=True, description="SOC compliance")
    VULNERABILITY_SCAN_ENABLED: bool = Field(default=True, description="Vulnerability scan")
    SECRET_DETECTION_ENABLED: bool = Field(default=True, description="Secret detection")
    
    MAX_CRITICAL_VULNERABILITIES: int = Field(default=0, ge=0, description="Max critical vulns")
    MAX_HIGH_VULNERABILITIES: int = Field(default=2, ge=0, description="Max high vulns")
    MAX_MEDIUM_VULNERABILITIES: int = Field(default=10, ge=0, description="Max medium vulns")
    
    # ==================== DevSecOps ====================
    GIT_REPO_URL: Optional[str] = Field(default=None, description="Git repository URL")
    GIT_BRANCH: str = Field(default="main", description="Git branch")
    GIT_USERNAME: Optional[str] = Field(default=None, description="Git username")
    GIT_TOKEN: Optional[str] = Field(default=None, description="Git token")
    
    # ==================== Observability ====================
    ELASTICSEARCH_URL: str = Field(default="http://localhost:9200", description="Elasticsearch URL")
    PROMETHEUS_URL: str = Field(default="http://localhost:9090", description="Prometheus URL")
    JAEGER_AGENT_HOST: str = Field(default="localhost", description="Jaeger host")
    JAEGER_AGENT_PORT: int = Field(default=6831, description="Jaeger port")
    
    # ==================== Logging ====================
    LOG_LEVEL: str = Field(default="INFO", description="Log level")
    LOG_FORMAT: str = Field(default="json", description="Log format")
    LOG_FILE_PATH: str = Field(default="./logs/workbench.log", description="Log file path")
    
    # ==================== Multi-Developer Support ====================
    MAX_CONCURRENT_WORKFLOWS: int = Field(default=10, ge=1, description="Max workflows")
    BRANCH_PREFIX: str = Field(default="feature/", description="Branch prefix")
    CONFLICT_RESOLUTION_STRATEGY: str = Field(default="manual", description="Conflict strategy")
    
    # ==================== Feature Flags ====================
    FEATURE_EXPERIMENTAL_AGENTS: bool = Field(default=False, description="Experimental agents")
    FEATURE_AUTO_DEPLOYMENT: bool = Field(default=False, description="Auto deployment")
    FEATURE_AI_CODE_REVIEW: bool = Field(default=True, description="AI code review")
    
    @validator("PRIMARY_LLM_PROVIDER")
    def validate_llm_provider(cls, v):
        """Validate LLM provider"""
        allowed = ["openai", "anthropic", "azure"]
        if v not in allowed:
            raise ValueError(f"LLM provider must be one of {allowed}")
        return v
    
    @validator("LOG_LEVEL")
    def validate_log_level(cls, v):
        """Validate log level"""
        allowed = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed:
            raise ValueError(f"Log level must be one of {allowed}")
        return v.upper()
    
    @property
    def postgres_url(self) -> str:
        """Get PostgreSQL connection URL"""
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )
    
    @property
    def redis_url(self) -> str:
        """Get Redis connection URL"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    def get_output_path(self, *paths) -> Path:
        """Get output path"""
        base = Path(self.OUTPUT_BASE_PATH)
        base.mkdir(parents=True, exist_ok=True)
        return base.joinpath(*paths)
    
    def get_template_path(self, *paths) -> Path:
        """Get template path"""
        return Path(self.TEMPLATE_PATH).joinpath(*paths)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "allow"  # Allow extra fields in .env file


# Global settings instance
settings = Settings()


# MSIL Design Principles
MSIL_DESIGN_PRINCIPLES = [
    "Single Responsibility Principle",
    "Loose Coupling",
    "High Cohesion",
    "Autonomy",
    "Decentralized Data Management",
    "API-First Design",
    "Statelessness",
    "Resilience",
    "Scalability",
    "Security",
    "Observability",
    "Versioning",
    "AI Assistance and Automation",
    "Integration Design",
]


# Microservice Categories
MICROSERVICE_CATEGORIES = [
    "Customer",
    "Operations",
    "General",
    "OCR",
    "Parking Management",
    "Partner",
    "Presales",
    "Sales",
]
