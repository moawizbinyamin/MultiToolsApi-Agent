"""
Configuration management for the multi-agent roommate matching system
Handles environment-specific settings and secure configuration
"""

import os
import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import json
from pathlib import Path

class Environment(Enum):
    """Application environments"""
    DEVELOPMENT = "development"
    TESTING = "testing"
    STAGING = "staging"
    PRODUCTION = "production"

@dataclass
class DatabaseConfig:
    """Database configuration"""
    host: str
    port: int
    name: str
    username: str
    password: str
    ssl_mode: bool = True
    pool_size: int = 10
    max_overflow: int = 20

@dataclass
class APIConfig:
    """API configuration"""
    openai_api_key: str
    gemini_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    rate_limit_per_minute: int = 60
    timeout_seconds: int = 30
    max_retries: int = 3

@dataclass
class SecurityConfig:
    """Security configuration"""
    secret_key: str
    jwt_expiration_hours: int = 24
    password_min_length: int = 8
    max_login_attempts: int = 5
    lockout_duration_minutes: int = 15
    enable_2fa: bool = False
    ssl_required: bool = True

@dataclass
class LoggingConfig:
    """Logging configuration"""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file_path: str = "logs/app.log"
    max_file_size_mb: int = 10
    backup_count: int = 5
    enable_console: bool = True
    enable_file: bool = True

@dataclass
class AgentConfig:
    """Agent system configuration"""
    max_concurrent_agents: int = 10
    default_timeout_seconds: int = 30
    retry_delay_seconds: float = 1.0
    max_retries: int = 3
    enable_parallel_execution: bool = True
    cache_results: bool = True
    cache_ttl_seconds: int = 3600

class Config:
    """Main configuration class"""
    
    def __init__(self, environment: Optional[Environment] = None):
        self.environment = environment or self._detect_environment()
        self._load_configuration()
        self._setup_logging()
    
    def _detect_environment(self) -> Environment:
        """Detect environment from environment variables"""
        env_str = os.getenv('ENVIRONMENT', 'development').lower()
        
        try:
            return Environment(env_str)
        except ValueError:
            logging.warning(f"Unknown environment: {env_str}, defaulting to development")
            return Environment.DEVELOPMENT
    
    def _load_configuration(self):
        """Load configuration based on environment"""
        # Load base configuration
        self._load_base_config()
        
        # Load environment-specific configuration
        self._load_environment_config()
        
        # Validate configuration
        self._validate_config()
    
    def _load_base_config(self):
        """Load base configuration"""
        self.app_name = "Roommate Matcher"
        self.version = "1.0.0"
        self.debug = self.environment == Environment.DEVELOPMENT
        
        # Database configuration
        self.database = DatabaseConfig(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', '5432')),
            name=os.getenv('DB_NAME', 'roommate_matcher'),
            username=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'password'),
            ssl_mode=os.getenv('DB_SSL', 'true').lower() == 'true',
            pool_size=int(os.getenv('DB_POOL_SIZE', '10')),
            max_overflow=int(os.getenv('DB_MAX_OVERFLOW', '20'))
        )
        
        # API configuration
        self.api = APIConfig(
            openai_api_key=os.getenv('OPENAI_API_KEY', ''),
            gemini_api_key=os.getenv('GEMINI_API_KEY'),
            anthropic_api_key=os.getenv('ANTHROPIC_API_KEY'),
            rate_limit_per_minute=int(os.getenv('API_RATE_LIMIT', '60')),
            timeout_seconds=int(os.getenv('API_TIMEOUT', '30')),
            max_retries=int(os.getenv('API_MAX_RETRIES', '3'))
        )
        
        # Security configuration
        self.security = SecurityConfig(
            secret_key=os.getenv('SECRET_KEY', self._generate_secret_key()),
            jwt_expiration_hours=int(os.getenv('JWT_EXPIRATION_HOURS', '24')),
            password_min_length=int(os.getenv('PASSWORD_MIN_LENGTH', '8')),
            max_login_attempts=int(os.getenv('MAX_LOGIN_ATTEMPTS', '5')),
            lockout_duration_minutes=int(os.getenv('LOCKOUT_DURATION_MINUTES', '15')),
            enable_2fa=os.getenv('ENABLE_2FA', 'false').lower() == 'true',
            ssl_required=os.getenv('SSL_REQUIRED', 'true').lower() == 'true'
        )
        
        # Logging configuration
        self.logging = LoggingConfig(
            level=os.getenv('LOG_LEVEL', 'INFO'),
            format=os.getenv('LOG_FORMAT', '%(asctime)s - %(name)s - %(levelname)s - %(message)s'),
            file_path=os.getenv('LOG_FILE_PATH', 'logs/app.log'),
            max_file_size_mb=int(os.getenv('LOG_MAX_FILE_SIZE_MB', '10')),
            backup_count=int(os.getenv('LOG_BACKUP_COUNT', '5')),
            enable_console=os.getenv('LOG_ENABLE_CONSOLE', 'true').lower() == 'true',
            enable_file=os.getenv('LOG_ENABLE_FILE', 'true').lower() == 'true'
        )
        
        # Agent configuration
        self.agents = AgentConfig(
            max_concurrent_agents=int(os.getenv('AGENT_MAX_CONCURRENT', '10')),
            default_timeout_seconds=int(os.getenv('AGENT_TIMEOUT', '30')),
            retry_delay_seconds=float(os.getenv('AGENT_RETRY_DELAY', '1.0')),
            max_retries=int(os.getenv('AGENT_MAX_RETRIES', '3')),
            enable_parallel_execution=os.getenv('AGENT_PARALLEL_EXECUTION', 'true').lower() == 'true',
            cache_results=os.getenv('AGENT_CACHE_RESULTS', 'true').lower() == 'true',
            cache_ttl_seconds=int(os.getenv('AGENT_CACHE_TTL', '3600'))
        )
    
    def _load_environment_config(self):
        """Load environment-specific configuration"""
        if self.environment == Environment.PRODUCTION:
            self._load_production_config()
        elif self.environment == Environment.STAGING:
            self._load_staging_config()
        elif self.environment == Environment.TESTING:
            self._load_testing_config()
        else:  # DEVELOPMENT
            self._load_development_config()
    
    def _load_production_config(self):
        """Load production-specific configuration"""
        self.debug = False
        self.security.ssl_required = True
        self.logging.level = "WARNING"
        self.api.rate_limit_per_minute = 100
        self.agents.max_concurrent_agents = 20
    
    def _load_staging_config(self):
        """Load staging-specific configuration"""
        self.debug = False
        self.security.ssl_required = True
        self.logging.level = "INFO"
        self.api.rate_limit_per_minute = 80
        self.agents.max_concurrent_agents = 15
    
    def _load_testing_config(self):
        """Load testing-specific configuration"""
        self.debug = True
        self.security.ssl_required = False
        self.logging.level = "DEBUG"
        self.api.rate_limit_per_minute = 1000  # High limit for testing
        self.agents.max_concurrent_agents = 5
    
    def _load_development_config(self):
        """Load development-specific configuration"""
        self.debug = True
        self.security.ssl_required = False
        self.logging.level = "DEBUG"
        self.api.rate_limit_per_minute = 200
        self.agents.max_concurrent_agents = 5
    
    def _validate_config(self):
        """Validate configuration"""
        errors = []
        
        # Validate required fields
        if not self.api.openai_api_key:
            errors.append("OPENAI_API_KEY is required")
        
        if not self.security.secret_key:
            errors.append("SECRET_KEY is required")
        
        if self.security.password_min_length < 6:
            errors.append("Password minimum length must be at least 6")
        
        if self.api.rate_limit_per_minute <= 0:
            errors.append("API rate limit must be positive")
        
        if errors:
            raise ValueError(f"Configuration validation failed: {', '.join(errors)}")
    
    def _setup_logging(self):
        """Setup logging configuration"""
        # Create logs directory
        log_dir = Path(self.logging.file_path).parent
        log_dir.mkdir(exist_ok=True)
        
        # Configure logging
        logging.basicConfig(
            level=getattr(logging, self.logging.level.upper()),
            format=self.logging.format,
            handlers=self._get_log_handlers()
        )
    
    def _get_log_handlers(self):
        """Get log handlers based on configuration"""
        handlers = []
        
        if self.logging.enable_console:
            console_handler = logging.StreamHandler()
            console_handler.setLevel(getattr(logging, self.logging.level.upper()))
            console_handler.setFormatter(logging.Formatter(self.logging.format))
            handlers.append(console_handler)
        
        if self.logging.enable_file:
            file_handler = logging.FileHandler(self.logging.file_path)
            file_handler.setLevel(getattr(logging, self.logging.level.upper()))
            file_handler.setFormatter(logging.Formatter(self.logging.format))
            handlers.append(file_handler)
        
        return handlers
    
    def _generate_secret_key(self) -> str:
        """Generate a secure secret key"""
        import secrets
        return secrets.token_urlsafe(32)
    
    def get_database_url(self) -> str:
        """Get database URL"""
        ssl_mode = "?sslmode=require" if self.database.ssl_mode else ""
        return f"postgresql://{self.database.username}:{self.database.password}@{self.database.host}:{self.database.port}/{self.database.name}{ssl_mode}"
    
    def get_redis_url(self) -> str:
        """Get Redis URL"""
        password = os.getenv('REDIS_PASSWORD', '')
        if password:
            return f"redis://:{password}@localhost:6379/0"
        return "redis://localhost:6379/0"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            'environment': self.environment.value,
            'app_name': self.app_name,
            'version': self.version,
            'debug': self.debug,
            'database': {
                'host': self.database.host,
                'port': self.database.port,
                'name': self.database.name,
                'ssl_mode': self.database.ssl_mode,
                'pool_size': self.database.pool_size,
                'max_overflow': self.database.max_overflow
            },
            'api': {
                'rate_limit_per_minute': self.api.rate_limit_per_minute,
                'timeout_seconds': self.api.timeout_seconds,
                'max_retries': self.api.max_retries,
                'has_openai_key': bool(self.api.openai_api_key),
                'has_gemini_key': bool(self.api.gemini_api_key),
                'has_anthropic_key': bool(self.api.anthropic_api_key)
            },
            'security': {
                'jwt_expiration_hours': self.security.jwt_expiration_hours,
                'password_min_length': self.security.password_min_length,
                'max_login_attempts': self.security.max_login_attempts,
                'lockout_duration_minutes': self.security.lockout_duration_minutes,
                'enable_2fa': self.security.enable_2fa,
                'ssl_required': self.security.ssl_required
            },
            'logging': {
                'level': self.logging.level,
                'file_path': self.logging.file_path,
                'max_file_size_mb': self.logging.max_file_size_mb,
                'backup_count': self.logging.backup_count,
                'enable_console': self.logging.enable_console,
                'enable_file': self.logging.enable_file
            },
            'agents': {
                'max_concurrent_agents': self.agents.max_concurrent_agents,
                'default_timeout_seconds': self.agents.default_timeout_seconds,
                'retry_delay_seconds': self.agents.retry_delay_seconds,
                'max_retries': self.agents.max_retries,
                'enable_parallel_execution': self.agents.enable_parallel_execution,
                'cache_results': self.agents.cache_results,
                'cache_ttl_seconds': self.agents.cache_ttl_seconds
            }
        }

# Global configuration instance
config = Config()
