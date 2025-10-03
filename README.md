# 🏠 Multi-Agent Roommate Matching System

A sophisticated roommate matching platform powered by multiple AI agents that work together to provide intelligent roommate recommendations and housing suggestions. Built with FastAPI, React, and advanced agent orchestration.

## 🌟 Features

### 🤖 Multi-Agent Architecture
- **Profile Analyzer Agent**: Analyzes user profiles for compatibility insights
- **Match Optimizer Agent**: Uses advanced algorithms to find optimal matches
- **Security Agent**: Handles secure API key management and validation
- **Room Hunter Agent**: Connects users to available housing options
- **Agent Coordinator**: Orchestrates agent execution with dependency management

### 🎯 Core Functionality
- **Smart Matching**: AI-powered compatibility scoring based on lifestyle, preferences, and habits
- **Real-time Analysis**: Live agent status monitoring and execution tracking
- **Secure Authentication**: Robust user authentication with session management
- **Housing Recommendations**: Intelligent room suggestions based on budget and location
- **Comprehensive Testing**: Full test suite with unit and integration tests

### 🔧 Technical Features
- **Modular Architecture**: Clean separation of concerns with specialized agents
- **Error Handling**: Robust error handling with retry mechanisms and exponential backoff
- **Input Validation**: Comprehensive input validation and type checking
- **Security**: Secure API key management and environment handling
- **Monitoring**: Built-in logging and monitoring capabilities
- **Deployment Ready**: Docker containers and production configuration

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React App     │    │   FastAPI       │    │   AI Agents     │
│   Frontend      │◄──►│   Backend       │◄──►│   System        │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User          │    │   CSV Data      │    │   OpenAI API    │
│   Interface     │    │   Management    │    │   Integration   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Agent System Architecture

```
Agent Coordinator
├── Profile Analyzer Agent
│   ├── Lifestyle Analysis
│   ├── Preference Analysis
│   └── Compatibility Factors
├── Match Optimizer Agent
│   ├── Compatibility Scoring
│   ├── Quality Factors
│   └── Match Ranking
├── Security Agent
│   ├── API Key Validation
│   ├── Environment Security
│   └── Access Control
└── Room Hunter Agent
    ├── Housing Filtering
    ├── Budget Analysis
    └── Location Matching
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker (optional, for containerized deployment)
- OpenAI API Key

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd roommate-matcher
```

2. **Backend Setup**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your API keys
```

3. **Frontend Setup**
```bash
# Install dependencies
npm install

# Set environment variables
cp .env.example .env.local
# Edit .env.local with your configuration
```

4. **Run the application**
```bash
# Start backend (Terminal 1)
python start_csv_server.py

# Start frontend (Terminal 2)
npm start
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## 🧪 Testing

### Run Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run all tests
pytest tests/ -v

# Run specific test categories
pytest tests/test_agents.py -v  # Agent tests
pytest tests/test_integration.py -v  # Integration tests
```

### Test Coverage
```bash
# Install coverage
pip install coverage

# Run tests with coverage
coverage run -m pytest tests/
coverage report
coverage html  # Generate HTML report
```

## 🐳 Docker Deployment

### Development
```bash
# Build and run with Docker Compose
docker-compose -f deployment/docker-compose.yml up --build
```

### Production
```bash
# Build production images
docker-compose -f deployment/docker-compose.yml -f deployment/docker-compose.prod.yml up --build -d

# View logs
docker-compose logs -f

# Scale services
docker-compose up --scale backend=3 --scale frontend=2
```

## ⚙️ Configuration

### Environment Variables

#### Backend (.env)
```bash
# API Keys
OPENAI_API_KEY=your_openai_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here  # Optional

# Application
ENVIRONMENT=production
SECRET_KEY=your_secret_key_here
DEBUG=false

# Security
SSL_REQUIRED=true
RATE_LIMIT_ENABLED=true
MAX_LOGIN_ATTEMPTS=5

# Logging
LOG_LEVEL=INFO
LOG_ENABLE_FILE=true
LOG_ENABLE_CONSOLE=true

# Agents
AGENT_MAX_CONCURRENT=10
AGENT_TIMEOUT=30
AGENT_MAX_RETRIES=3
```

#### Frontend (.env.local)
```bash
REACT_APP_API_URL=http://localhost:8000
REACT_APP_ENVIRONMENT=production
```

### Configuration Files

The application uses a hierarchical configuration system:

1. **Base Configuration**: Default settings
2. **Environment Configuration**: Environment-specific overrides
3. **Runtime Configuration**: Dynamic configuration updates

## 🔒 Security

### API Key Management
- Secure environment variable handling
- API key validation and rotation
- Rate limiting and access control
- Comprehensive security auditing

### Data Protection
- Input validation and sanitization
- Secure session management
- Password hashing (SHA-256)
- HTTPS enforcement in production

### Security Best Practices
- Non-root container execution
- Secret management
- Regular security audits
- Dependency vulnerability scanning

## 📊 Monitoring

### Logging
- Structured logging with configurable levels
- Log rotation and archival
- Centralized log aggregation
- Real-time log monitoring

### Metrics
- Agent execution metrics
- API performance metrics
- System health monitoring
- Custom business metrics

### Health Checks
- Application health endpoints
- Database connectivity checks
- External API availability
- Resource utilization monitoring

## 🔧 Development

### Code Structure
```
roommate-matcher/
├── agents/                 # AI Agent System
│   ├── core/              # Base agent classes
│   ├── specialized/       # Specialized agents
│   └── __init__.py
├── config/                # Configuration management
├── data/                  # Data management
├── deployment/            # Deployment configurations
├── logs/                  # Application logs
├── src/                   # Frontend React app
├── tests/                 # Test suite
├── main_csv.py           # Backend entry point
├── requirements.txt       # Python dependencies
└── package.json          # Node.js dependencies
```

### Adding New Agents

1. **Create Agent Class**
```python
from agents.core.base_agent import BaseAgent, AgentResult

class MyCustomAgent(BaseAgent):
    def __init__(self):
        super().__init__("MyCustomAgent")
    
    async def execute(self, input_data):
        # Agent logic here
        return AgentResult(success=True, data={})
    
    def validate_input(self, input_data):
        # Input validation logic
        return True
```

2. **Register with Coordinator**
```python
coordinator = AgentCoordinator()
coordinator.register_agent(MyCustomAgent())
```

3. **Add Tests**
```python
def test_my_custom_agent():
    agent = MyCustomAgent()
    # Test logic here
```

### Code Quality

#### Linting
```bash
# Python
flake8 .
black .
isort .

# TypeScript
npm run lint
npm run type-check
```

#### Pre-commit Hooks
```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install

# Run on all files
pre-commit run --all-files
```

## 🚀 Production Deployment

### Environment Setup
1. **Server Requirements**
   - Ubuntu 20.04+ or similar
   - Docker and Docker Compose
   - Nginx (for reverse proxy)
   - SSL certificates

2. **Deployment Steps**
```bash
# Clone repository
git clone <repository-url>
cd roommate-matcher

# Set production environment variables
cp .env.example .env.production
# Edit .env.production

# Build and deploy
docker-compose -f deployment/docker-compose.yml up -d

# Verify deployment
curl http://localhost/health
```

### Scaling
```bash
# Scale backend services
docker-compose up --scale backend=3

# Scale frontend services
docker-compose up --scale frontend=2

# Add load balancer
docker-compose -f deployment/docker-compose.yml -f deployment/load-balancer.yml up -d
```

### Monitoring Setup
```bash
# Start monitoring stack
docker-compose -f deployment/monitoring.yml up -d

# Access monitoring
# Prometheus: http://localhost:9090
# Grafana: http://localhost:3001
```

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Run the test suite
5. Submit a pull request

### Code Standards
- Follow PEP 8 for Python code
- Use TypeScript for frontend code
- Write comprehensive tests
- Document new features
- Follow semantic versioning

### Pull Request Process
1. Ensure all tests pass
2. Update documentation
3. Add changelog entry
4. Request code review
5. Merge after approval

## 📝 API Documentation

### Agent Endpoints

#### Get Agent Status
```http
GET /api/agents/status
```

#### Execute Workflow
```http
POST /api/agents/workflow
Content-Type: application/json

{
  "workflow_id": "matching_workflow",
  "input_data": {
    "user_profile": {...},
    "potential_matches": [...]
  },
  "agent_configs": [
    {
      "agent": "ProfileAnalyzer",
      "dependencies": []
    },
    {
      "agent": "MatchOptimizer", 
      "dependencies": ["ProfileAnalyzer"]
    }
  ]
}
```

#### Get Room Recommendations
```http
GET /api/room-recommendations/{user_id}
```

### Authentication Endpoints

#### User Signup
```http
POST /api/auth/signup
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "securepassword"
}
```

#### User Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "securepassword"
}
```

## 🐛 Troubleshooting

### Common Issues

#### Agent Execution Failures
```bash
# Check agent logs
tail -f logs/agents.log

# Verify API keys
python check_openai.py
```

#### Database Connection Issues
```bash
# Check database connectivity
python -c "from config.settings import config; print(config.get_database_url())"
```

#### Frontend Build Issues
```bash
# Clear node modules
rm -rf node_modules package-lock.json
npm install

# Check TypeScript errors
npm run type-check
```

### Performance Optimization

#### Backend Optimization
- Enable Redis caching
- Optimize database queries
- Implement connection pooling
- Use async/await patterns

#### Frontend Optimization
- Implement code splitting
- Use React.memo for components
- Optimize bundle size
- Enable service worker caching

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for GPT-3.5-turbo API
- FastAPI for the excellent web framework
- React for the frontend framework
- The open-source community for various dependencies

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the troubleshooting guide

---

**Built with ❤️ using modern AI agent architecture**