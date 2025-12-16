# Agentic Cybersecurity Assistant

A production-grade, multi-agent AI system for autonomous security analysis, threat intelligence gathering, and incident response recommendations. Built with LangChain, LangGraph, and FastAPI.

## Overview

The Agentic Cybersecurity Assistant demonstrates advanced AI agent orchestration for real-world security operations. It features a specialized multi-agent architecture that works collaboratively to analyze security threats, retrieve threat intelligence, and generate actionable incident response recommendations.

### Key Features

- **Multi-Agent Architecture**: Four specialized agents (Planner, Researcher, Analyzer, Responder) working autonomously through LangGraph orchestration
- **RAG-Based Knowledge Retrieval**: Vector database integration for semantic search over cybersecurity documentation and threat intelligence
- **File Risk Analysis**: Scans uploaded files for security threats, suspicious patterns, and vulnerabilities
- **URL Risk Analysis**: Evaluates URLs for phishing, malware, and reputation risks
- **System Log Analysis**: Parses and identifies security incidents from log files
- **Incident Response Engine**: Generates prioritized remediation recommendations
- **Interactive Dashboard**: Real-time web interface for security analysis
- **REST API**: Comprehensive API for integration with security tools
- **Production-Ready**: Modular architecture, comprehensive logging, error handling

## Project Structure

```
cybersecurity-assistant/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration management
│   ├── rag_system.py           # RAG knowledge base system
│   ├── agents.py               # Multi-agent system with LangGraph
│   ├── analysis_engines.py     # File, URL, and log analyzers
│   └── __init__.py
├── frontend/
│   └── index.html              # Interactive web dashboard
├── docs/
│   ├── API_DOCUMENTATION.md    # REST API specification
│   ├── ARCHITECTURE.md         # System architecture details
│   └── DEPLOYMENT_GUIDE.md     # Deployment instructions
├── data/
│   └── vector_db/              # Vector database storage
├── requirements.txt            # Python dependencies
├── README.md                   # This file
└── .env.example               # Environment variables template
```

## System Architecture

### Multi-Agent Workflow

The system implements a sophisticated agent orchestration workflow:

1. **Planner Agent**: Decomposes security tasks into specific subtasks and creates an execution plan
2. **Researcher Agent**: Gathers threat intelligence from the knowledge base using semantic search
3. **Analyzer Agent**: Performs detailed security analysis based on gathered intelligence
4. **Responder Agent**: Generates prioritized incident response recommendations

Agents communicate through LangGraph, which manages state transitions and ensures coordinated execution.

### RAG System

The RAG (Retrieval-Augmented Generation) system provides:

- **Vector Database**: Uses Chroma or FAISS for efficient semantic search
- **Knowledge Base**: Pre-populated with OWASP guidelines, malware types, incident response procedures, and more
- **Embedding Generation**: OpenAI embeddings for semantic understanding
- **Retrieval Pipeline**: Context-aware document retrieval for agent decision-making

### Analysis Engines

Three specialized analysis engines:

- **FileAnalyzer**: Pattern matching for suspicious code, credentials, and SQL injection attempts
- **URLAnalyzer**: Domain reputation, phishing indicators, and SSL/TLS validation
- **LogAnalyzer**: Failed authentication detection, anomaly identification, and incident extraction

## Installation

### Prerequisites

- Python 3.9+
- OpenAI API key
- Virtual environment (recommended)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd cybersecurity-assistant
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

5. **Run the backend**
   ```bash
   cd backend
   python main.py
   ```

6. **Access the dashboard**
   Open `frontend/index.html` in your browser or serve it via a web server:
   ```bash
   cd frontend
   python -m http.server 8080
   ```

## Usage

### API Endpoints

#### File Analysis
```bash
curl -X POST http://localhost:8000/api/analyze/file \
  -F "file=@/path/to/file.txt"
```

#### URL Analysis
```bash
curl -X POST http://localhost:8000/api/analyze/url \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com", "check_reputation": true}'
```

#### Log Analysis
```bash
curl -X POST http://localhost:8000/api/analyze/logs \
  -H "Content-Type: application/json" \
  -d '{"log_content": "...", "log_type": "system"}'
```

#### Multi-Agent Analysis
```bash
curl -X POST http://localhost:8000/api/analyze/agent \
  -H "Content-Type: application/json" \
  -d '{"task": "Analyze potential ransomware attack indicators", "analysis_type": "comprehensive"}'
```

#### Knowledge Base Search
```bash
curl http://localhost:8000/api/knowledge-base/search?query=SQL+injection&limit=5
```

### Web Dashboard

The interactive dashboard provides:

- **File Upload**: Analyze files for threats
- **URL Scanner**: Check URLs for security risks
- **Log Parser**: Analyze system logs for incidents
- **Agent Analysis**: Run multi-agent security analysis
- **Knowledge Search**: Query the cybersecurity knowledge base
- **Real-time Results**: View analysis results and recommendations
- **Statistics**: Track analysis metrics

## Configuration

### Environment Variables

```env
# LLM Configuration
OPENAI_API_KEY=your_api_key_here
LLM_MODEL=gpt-4-turbo

# Vector Database
VECTOR_DB_TYPE=chroma  # or faiss
VECTOR_DB_PATH=./data/vector_db

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False

# Security
MAX_FILE_SIZE=10485760  # 10MB
ALLOWED_FILE_TYPES=.txt,.log,.json,.csv,.pdf,.md

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log
```

## API Response Format

### Successful Analysis Response
```json
{
  "analysis_id": "file_1234567890",
  "timestamp": "2024-01-15T10:30:00Z",
  "status": "completed",
  "results": {
    "risk_score": 45,
    "basic_analysis": {...},
    "llm_analysis": "..."
  },
  "recommendations": [
    "Remove embedded scripts",
    "Check for SQL injection vulnerabilities"
  ]
}
```

### Error Response
```json
{
  "detail": "Error message describing what went wrong"
}
```

## Security Considerations

1. **API Key Management**: Store OpenAI API keys securely using environment variables
2. **File Upload**: Implement file size limits and type validation
3. **Rate Limiting**: Add rate limiting for production deployments
4. **Authentication**: Implement API authentication for production use
5. **HTTPS**: Use HTTPS in production environments
6. **Data Privacy**: Implement data retention policies for analysis results
7. **Logging**: Monitor and audit all security analysis activities

## Performance Optimization

- **Caching**: Vector database caches embeddings for fast retrieval
- **Batch Processing**: Support for batch analysis of multiple files
- **Async Operations**: Non-blocking API endpoints for long-running analyses
- **Database Indexing**: Optimized vector database indexes for semantic search

## Deployment

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ .

CMD ["python", "main.py"]
```

### Production Checklist

- [ ] Set up HTTPS/SSL certificates
- [ ] Configure rate limiting
- [ ] Implement API authentication
- [ ] Set up monitoring and alerting
- [ ] Configure backup strategy for vector database
- [ ] Set up log aggregation
- [ ] Test disaster recovery procedures
- [ ] Document runbooks for common issues

## Demo Use Cases

### 1. Ransomware Threat Assessment
```
Task: "We detected suspicious file encryption activity on our file servers. 
Analyze potential ransomware attack indicators and provide response recommendations."
```

### 2. Phishing Campaign Analysis
```
Task: "Our security team received suspicious emails with shortened URLs. 
Analyze the URLs for phishing indicators and provide remediation steps."
```

### 3. Log Incident Investigation
```
Task: "Paste your security logs here for analysis of failed authentication attempts 
and potential unauthorized access incidents."
```

## Testing

Run the test suite:
```bash
pytest tests/
```

Test individual components:
```bash
# Test RAG system
python -c "from backend.rag_system import initialize_knowledge_base; kb = initialize_knowledge_base(); print(kb.retrieve('SQL injection'))"

# Test agents
python -c "from backend.agents import CybersecurityAgents; agents = CybersecurityAgents(kb); result = agents.run_analysis('Analyze phishing risks')"
```

## Troubleshooting

### OpenAI API Errors
- Verify API key is correct
- Check API quota and billing
- Ensure model name is valid

### Vector Database Issues
- Check disk space for database storage
- Verify database path permissions
- Reinitialize database if corrupted

### Performance Issues
- Reduce knowledge base query limit
- Implement caching layer
- Use smaller embedding models

## Contributing

Contributions are welcome! Areas for enhancement:

- Additional analysis engines (DNS, network traffic)
- Integration with threat intelligence feeds
- Enhanced visualization dashboard
- Multi-language support
- Custom agent types

## License

This project is provided as a portfolio demonstration of agentic AI capabilities.

## Support

For issues, questions, or suggestions:
1. Check the documentation in `/docs`
2. Review API responses for error details
3. Check application logs for debugging information

## Future Enhancements

- Real-time threat feed integration
- Machine learning-based anomaly detection
- Integration with SIEM platforms
- Automated playbook execution
- Advanced visualization and reporting
- Multi-user collaboration features
- Custom agent development framework

## References

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework/)

---

**Created with ❤️ for cybersecurity professionals and AI enthusiasts**
