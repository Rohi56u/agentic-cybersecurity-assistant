# Agentic Cybersecurity Assistant - Architecture Documentation

## System Overview

The Agentic Cybersecurity Assistant is a sophisticated multi-agent AI system designed for autonomous security analysis and incident response. It combines advanced language models, vector databases, and specialized analysis engines to provide comprehensive threat assessment.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Frontend (Web Dashboard)                     │
│                    (HTML/CSS/JavaScript)                         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    HTTP/REST API
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                    FastAPI Backend Server                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              API Endpoint Layer                          │  │
│  │  - File Analysis  - URL Analysis  - Log Analysis        │  │
│  │  - Agent Analysis - Knowledge Search - Statistics       │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                          │
│  ┌────────────────────▼──────────────────────────────────────┐  │
│  │           Analysis Engines Layer                         │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │  │
│  │  │ FileAnalyzer │  │ URLAnalyzer  │  │ LogAnalyzer  │   │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │  │
│  └────────────────────┬──────────────────────────────────────┘  │
│                       │                                          │
│  ┌────────────────────▼──────────────────────────────────────┐  │
│  │        Multi-Agent Orchestration Layer (LangGraph)       │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │  │
│  │  │   Planner    │  │  Researcher  │  │   Analyzer   │   │  │
│  │  │    Agent     │→ │    Agent     │→ │    Agent     │   │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │  │
│  │                           │                               │  │
│  │                    ┌──────▼──────────┐                    │  │
│  │                    │   Responder     │                    │  │
│  │                    │    Agent        │                    │  │
│  │                    └─────────────────┘                    │  │
│  └────────────────────┬──────────────────────────────────────┘  │
│                       │                                          │
│  ┌────────────────────▼──────────────────────────────────────┐  │
│  │         RAG System (Knowledge Retrieval)                  │  │
│  │  ┌──────────────────────────────────────────────────┐    │  │
│  │  │  Vector Database (Chroma/FAISS)                 │    │  │
│  │  │  - Cybersecurity Knowledge Base                 │    │  │
│  │  │  - Embeddings (OpenAI)                          │    │  │
│  │  │  - Semantic Search                              │    │  │
│  │  └──────────────────────────────────────────────────┘    │  │
│  └────────────────────┬──────────────────────────────────────┘  │
│                       │                                          │
│  ┌────────────────────▼──────────────────────────────────────┐  │
│  │         LLM Integration Layer (OpenAI)                    │  │
│  │  - GPT-4 Turbo for agent reasoning                       │  │
│  │  - Structured output parsing                             │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Frontend Layer

**Technology**: HTML5, CSS3, JavaScript (Vanilla)

**Responsibilities**:
- User interface for security analysis
- File upload handling
- Real-time result display
- API communication
- Statistics dashboard

**Key Features**:
- Responsive design
- Tab-based navigation
- Loading states and error handling
- Real-time statistics updates
- Result visualization

### 2. FastAPI Backend

**Technology**: FastAPI, Uvicorn, Pydantic

**Responsibilities**:
- HTTP API endpoint handling
- Request validation
- Response formatting
- Background task management
- Error handling and logging

**Key Endpoints**:
- `/api/analyze/file` - File analysis
- `/api/analyze/url` - URL analysis
- `/api/analyze/logs` - Log analysis
- `/api/analyze/agent` - Multi-agent analysis
- `/api/knowledge-base/search` - Knowledge search
- `/api/results/{id}` - Result retrieval
- `/api/stats` - Statistics

### 3. Analysis Engines

#### FileAnalyzer
```python
class FileAnalyzer:
    - Basic pattern detection (scripts, SQL, commands, credentials)
    - LLM-based deep analysis
    - Risk score calculation (0-100)
    - Recommendation generation
```

**Detection Patterns**:
- Script tags (`<script>`)
- SQL keywords (DROP, DELETE, INSERT, UPDATE)
- Command execution patterns (exec, system, subprocess)
- Credential patterns (password, api_key, secret, token)
- Suspicious URLs

#### URLAnalyzer
```python
class URLAnalyzer:
    - Domain reputation assessment
    - Phishing indicator detection
    - URL structure analysis
    - LLM-based risk assessment
```

**Suspicious Indicators**:
- Unencrypted HTTP
- URL shorteners
- Suspicious keywords (admin, login, verify)
- Excessive subdomains
- IP addresses instead of domains
- Unusually long URLs

#### LogAnalyzer
```python
class LogAnalyzer:
    - Error/warning counting
    - Failed authentication detection
    - Access denial tracking
    - Suspicious IP extraction
    - LLM-based incident identification
```

**Detectable Incidents**:
- Multiple failed authentication attempts
- Access denied events
- Suspicious IP addresses
- Error patterns
- Security event anomalies

### 4. Multi-Agent System (LangGraph)

**Architecture**: DAG-based workflow with four specialized agents

#### Agent Workflow

```
Input Task
    │
    ▼
┌─────────────────────────┐
│   Planner Agent         │
│ - Decompose task        │
│ - Create execution plan │
│ - Identify subtasks     │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Researcher Agent       │
│ - Extract key terms     │
│ - Query knowledge base  │
│ - Gather intelligence   │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│   Analyzer Agent        │
│ - Perform analysis      │
│ - Identify threats      │
│ - Assess risks          │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Responder Agent        │
│ - Generate responses    │
│ - Prioritize actions    │
│ - Create recommendations│
└──────────┬──────────────┘
           │
           ▼
      Output Results
```

#### Agent Responsibilities

**Planner Agent**:
- Breaks down complex security tasks
- Creates structured execution plans
- Identifies analysis priorities
- Manages task dependencies

**Researcher Agent**:
- Extracts relevant search terms
- Queries the knowledge base
- Retrieves threat intelligence
- Provides context for analysis

**Analyzer Agent**:
- Performs detailed security analysis
- Identifies threats and vulnerabilities
- Assesses risk levels
- Evaluates impact

**Responder Agent**:
- Generates incident response plans
- Prioritizes remediation actions
- Creates actionable recommendations
- Suggests immediate vs. long-term actions

### 5. RAG System (Knowledge Retrieval)

**Technology**: LangChain, Chroma/FAISS, OpenAI Embeddings

**Components**:

```
Knowledge Base Documents
    │
    ▼
Text Splitter (1000 chars, 200 overlap)
    │
    ▼
OpenAI Embeddings (Vector Generation)
    │
    ▼
Vector Database (Chroma/FAISS)
    │
    ▼
Similarity Search (Semantic Matching)
    │
    ▼
Retrieved Documents → Agents
```

**Knowledge Base Content**:
- OWASP Top 10 Web Security
- Malware types and detection
- Incident response procedures
- Network security best practices
- Phishing and social engineering
- Cryptography and encryption
- Vulnerability assessment
- Cloud security
- Endpoint security
- Compliance standards

**Retrieval Strategy**:
- Semantic similarity search (k=5 by default)
- Metadata filtering (source, category)
- Relevance scoring
- Context window optimization

### 6. LLM Integration

**Model**: GPT-4 Turbo (configurable)

**Usage**:
- Agent reasoning and decision-making
- Threat analysis and assessment
- Risk scoring
- Recommendation generation
- Structured output parsing (JSON)

**Integration Points**:
- Agent prompts and responses
- File/URL/Log analysis
- Knowledge retrieval augmentation
- Result synthesis

## Data Flow

### File Analysis Flow

```
User Upload
    │
    ▼
FastAPI Endpoint
    │
    ├─→ Validate (size, type)
    │
    ├─→ FileAnalyzer
    │   ├─→ Basic Pattern Detection
    │   ├─→ LLM Analysis
    │   ├─→ Risk Score Calculation
    │   └─→ Recommendations
    │
    ├─→ Store Results
    │
    └─→ Return Response
```

### Multi-Agent Analysis Flow

```
User Task
    │
    ▼
FastAPI Endpoint (Async)
    │
    ├─→ Create Analysis ID
    │
    ├─→ Background Task
    │   │
    │   ├─→ LangGraph Workflow
    │   │   ├─→ Planner Node
    │   │   ├─→ Researcher Node (RAG Query)
    │   │   ├─→ Analyzer Node
    │   │   └─→ Responder Node
    │   │
    │   └─→ Store Results
    │
    └─→ Return Analysis ID
        │
        ▼
    User Polls for Results
```

## State Management

### AgentState (LangGraph)

```python
class AgentState(TypedDict):
    messages: Sequence[BaseMessage]  # Conversation history
    task: str                         # Original security task
    analysis_results: dict            # Structured analysis output
    recommendations: list[str]        # Generated recommendations
    current_agent: str               # Current agent in workflow
```

### Analysis Results Storage

```python
analysis_results = {
    "analysis_id": {
        "status": "completed",
        "timestamp": "ISO-8601",
        "results": {...},
        "recommendations": [...]
    }
}
```

## Error Handling

### Error Hierarchy

```
APIException
├── ValidationError (400)
│   ├── Invalid file format
│   ├── Invalid URL
│   └── Empty input
├── NotFoundError (404)
│   └── Analysis ID not found
└── ServerError (500)
    ├── LLM API error
    ├── Database error
    └── Processing error
```

### Retry Strategy

- Exponential backoff for LLM calls
- Database reconnection attempts
- Graceful degradation for optional features

## Performance Considerations

### Optimization Techniques

1. **Vector Database Indexing**: FAISS/Chroma handle efficient similarity search
2. **Embedding Caching**: Pre-computed embeddings for knowledge base
3. **Async Processing**: Non-blocking API endpoints for long operations
4. **Batch Operations**: Support for analyzing multiple items
5. **Response Streaming**: Large results streamed to client

### Scalability

**Current Limitations**:
- Single-threaded LLM processing
- In-memory result storage
- No distributed processing

**Scaling Strategies**:
- Message queue (Celery, RabbitMQ)
- Distributed LLM inference
- Database-backed result storage
- Load balancing across instances

## Security Architecture

### Data Protection

- API input validation
- File size limits
- File type restrictions
- SQL injection prevention (parameterized queries)
- XSS prevention (JSON encoding)

### API Security

- CORS configuration
- Rate limiting (recommended)
- API key authentication (recommended for production)
- HTTPS enforcement (recommended)

### Credential Management

- Environment variables for sensitive data
- No hardcoded secrets
- API key rotation support

## Deployment Architecture

### Development

```
Local Machine
├── Python Virtual Environment
├── FastAPI Dev Server (Uvicorn)
├── Vector Database (Local)
└── Frontend (Static HTML)
```

### Production

```
Docker Container
├── FastAPI Server
├── Vector Database
├── Persistent Storage
└── Logging/Monitoring

Load Balancer
├── Multiple Container Instances
├── Health Checks
└── Auto-scaling
```

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | HTML5/CSS3/JavaScript | User interface |
| API | FastAPI | REST API framework |
| Server | Uvicorn | ASGI server |
| Agents | LangChain/LangGraph | Agent orchestration |
| LLM | OpenAI GPT-4 | Language model |
| Embeddings | OpenAI Embeddings | Vector generation |
| Vector DB | Chroma/FAISS | Knowledge storage |
| Validation | Pydantic | Data validation |
| Async | asyncio | Concurrent processing |

## Extension Points

### Adding New Agents

1. Create agent class inheriting from base agent
2. Define agent responsibilities and tools
3. Add node to LangGraph workflow
4. Connect edges to workflow

### Adding New Analysis Engines

1. Create analyzer class with `analyze()` method
2. Implement pattern detection
3. Integrate with FastAPI endpoint
4. Add to results storage

### Adding New Knowledge Sources

1. Create documents in RAG format
2. Add to knowledge base initialization
3. Include metadata for filtering
4. Verify embeddings and retrieval

## Monitoring and Observability

### Logging

- Application logs: `logs/app.log`
- Request/response logging
- Error stack traces
- Agent execution traces

### Metrics

- Analysis count by type
- Average processing time
- Error rates
- Knowledge base query frequency

### Health Checks

- `/health` endpoint
- Component status verification
- Database connectivity
- LLM API availability

## Future Architecture Enhancements

1. **Distributed Processing**: Celery for background tasks
2. **Real-time Updates**: WebSocket support
3. **Advanced Caching**: Redis for result caching
4. **Threat Feed Integration**: Live threat intelligence
5. **Custom Agents**: User-defined agent framework
6. **Multi-model Support**: Support for multiple LLM providers
7. **Persistent Storage**: Database for long-term result storage
8. **Advanced Analytics**: Dashboard with historical trends

---

**Last Updated**: January 2024
