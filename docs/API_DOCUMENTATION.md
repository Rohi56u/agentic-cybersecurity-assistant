# Agentic Cybersecurity Assistant - API Documentation

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API is open. For production, implement API key authentication:

```
Authorization: Bearer YOUR_API_KEY
```

## Response Format

All responses are in JSON format. Successful responses include a 2xx status code, while errors include 4xx or 5xx status codes.

## Endpoints

### 1. Health Check

**Endpoint**: `GET /health`

**Description**: Check API health status and component initialization.

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "components": {
    "rag_system": "initialized",
    "agents": "initialized",
    "analysis_engines": "initialized"
  }
}
```

---

### 2. File Analysis

**Endpoint**: `POST /api/analyze/file`

**Description**: Analyze uploaded file for security threats, suspicious patterns, and vulnerabilities.

**Request**:
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: File upload

**Example**:
```bash
curl -X POST http://localhost:8000/api/analyze/file \
  -F "file=@suspicious_file.txt"
```

**Response**:
```json
{
  "analysis_id": "file_1705315800.123456",
  "timestamp": "2024-01-15T10:30:00Z",
  "status": "completed",
  "results": {
    "file_name": "suspicious_file.txt",
    "file_hash": "abc123def456...",
    "file_size": 1024,
    "basic_analysis": {
      "suspicious_patterns": {
        "script_tags": 0,
        "sql_keywords": 2,
        "command_execution": 1,
        "credential_patterns": 3,
        "suspicious_urls": 0
      },
      "total_lines": 50,
      "file_extension": "txt"
    },
    "llm_analysis": "File contains potential SQL injection attempts and hardcoded credentials...",
    "risk_score": 65
  },
  "recommendations": [
    "Check for SQL injection vulnerabilities",
    "Ensure credentials are not hardcoded in files"
  ]
}
```

**Status Codes**:
- `200`: Analysis completed successfully
- `400`: Invalid file format or file too large
- `500`: Server error during analysis

---

### 3. URL Analysis

**Endpoint**: `POST /api/analyze/url`

**Description**: Analyze URL for phishing, malware, and reputation risks.

**Request**:
```json
{
  "url": "https://example.com/login",
  "check_reputation": true
}
```

**Example**:
```bash
curl -X POST http://localhost:8000/api/analyze/url \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://suspicious-site.com",
    "check_reputation": true
  }'
```

**Response**:
```json
{
  "analysis_id": "url_1705315800.123456",
  "timestamp": "2024-01-15T10:30:00Z",
  "status": "completed",
  "results": {
    "url": "https://suspicious-site.com",
    "basic_analysis": {
      "suspicious_indicators": {
        "uses_http": false,
        "suspicious_domain": false,
        "suspicious_keywords": true,
        "excessive_subdomains": false,
        "ip_address": false,
        "long_url": false
      },
      "domain": "suspicious-site.com",
      "path": "/"
    },
    "llm_analysis": "URL contains suspicious keywords commonly used in phishing...",
    "risk_score": 72
  },
  "recommendations": [
    "URL contains suspicious keywords - may be phishing attempt",
    "Verify legitimacy before clicking"
  ]
}
```

**Parameters**:
- `url` (string, required): Full URL to analyze
- `check_reputation` (boolean, optional): Check domain reputation (default: true)

**Status Codes**:
- `200`: Analysis completed successfully
- `400`: Invalid URL format
- `500`: Server error during analysis

---

### 4. Log Analysis

**Endpoint**: `POST /api/analyze/logs`

**Description**: Analyze system logs for security incidents and anomalies.

**Request**:
```json
{
  "log_content": "2024-01-15 10:30:00 ERROR Authentication failed for user admin...",
  "log_type": "system"
}
```

**Example**:
```bash
curl -X POST http://localhost:8000/api/analyze/logs \
  -H "Content-Type: application/json" \
  -d '{
    "log_content": "2024-01-15 10:30:00 ERROR Failed authentication attempt\n2024-01-15 10:31:00 WARNING Access denied",
    "log_type": "security"
  }'
```

**Response**:
```json
{
  "analysis_id": "logs_1705315800.123456",
  "timestamp": "2024-01-15T10:30:00Z",
  "status": "completed",
  "results": {
    "total_lines": 100,
    "basic_analysis": {
      "error_count": 15,
      "warning_count": 8,
      "failed_authentication": 12,
      "access_denied": 5,
      "suspicious_ips": ["192.0.2.1", "198.51.100.2"],
      "total_lines": 100
    },
    "llm_analysis": "Multiple failed authentication attempts detected from suspicious IP addresses...",
    "risk_score": 78
  },
  "incidents": [
    "Multiple failed authentication attempts: 12",
    "Multiple access denied events: 5",
    "Suspicious IP addresses detected: 192.0.2.1, 198.51.100.2"
  ]
}
```

**Parameters**:
- `log_content` (string, required): Log content to analyze
- `log_type` (string, optional): Type of logs (system, application, security, web) (default: system)

**Status Codes**:
- `200`: Analysis completed successfully
- `400`: Empty log content
- `500`: Server error during analysis

---

### 5. Multi-Agent Analysis

**Endpoint**: `POST /api/analyze/agent`

**Description**: Run comprehensive multi-agent security analysis. This endpoint is asynchronous and returns immediately with an analysis ID.

**Request**:
```json
{
  "task": "Analyze potential ransomware attack indicators in our environment",
  "analysis_type": "comprehensive"
}
```

**Example**:
```bash
curl -X POST http://localhost:8000/api/analyze/agent \
  -H "Content-Type: application/json" \
  -d '{
    "task": "We detected suspicious file encryption activity. Analyze for ransomware indicators.",
    "analysis_type": "comprehensive"
  }'
```

**Response** (Immediate):
```json
{
  "analysis_id": "agent_1705315800.123456",
  "status": "processing",
  "message": "Analysis started. Check /api/results/{analysis_id} for results."
}
```

**Parameters**:
- `task` (string, required): Security task or concern to analyze
- `analysis_type` (string, optional): Type of analysis - comprehensive, quick, threat_hunting (default: comprehensive)

**Status Codes**:
- `202`: Analysis accepted and started
- `400`: Invalid task
- `500`: Server error

---

### 6. Get Analysis Results

**Endpoint**: `GET /api/results/{analysis_id}`

**Description**: Retrieve results of a previous analysis (useful for async operations).

**Example**:
```bash
curl http://localhost:8000/api/results/agent_1705315800.123456
```

**Response** (Processing):
```json
{
  "analysis_id": "agent_1705315800.123456",
  "status": "processing",
  "task": "Analyze potential ransomware attack indicators"
}
```

**Response** (Completed):
```json
{
  "analysis_id": "agent_1705315800.123456",
  "status": "completed",
  "task": "Analyze potential ransomware attack indicators",
  "analysis_results": {
    "threats_identified": ["Ransomware", "File encryption"],
    "risk_assessment": "High"
  },
  "recommendations": [
    ["Isolate affected systems immediately"],
    ["Disable network access to prevent spread"],
    ["Preserve evidence for forensic analysis"]
  ],
  "messages": [...]
}
```

**Status Codes**:
- `200`: Results retrieved
- `404`: Analysis ID not found
- `500`: Server error

---

### 7. Knowledge Base Search

**Endpoint**: `GET /api/knowledge-base/search`

**Description**: Search the cybersecurity knowledge base for relevant information.

**Parameters**:
- `query` (string, required): Search query
- `limit` (integer, optional): Maximum results to return (default: 5, max: 10)

**Example**:
```bash
curl "http://localhost:8000/api/knowledge-base/search?query=SQL+injection&limit=5"
```

**Response**:
```json
{
  "query": "SQL injection",
  "results_count": 3,
  "results": [
    {
      "content": "SQL injection is a code injection technique used to attack data-driven applications...",
      "metadata": {
        "source": "owasp",
        "category": "web_security"
      }
    },
    {
      "content": "Common SQL injection keywords include DROP, DELETE, INSERT, UPDATE...",
      "metadata": {
        "source": "vulnerability_assessment",
        "category": "testing"
      }
    }
  ]
}
```

**Status Codes**:
- `200`: Search completed successfully
- `400`: Empty query
- `500`: Server error

---

### 8. Statistics

**Endpoint**: `GET /api/stats`

**Description**: Get analysis statistics and metrics.

**Example**:
```bash
curl http://localhost:8000/api/stats
```

**Response**:
```json
{
  "total_analyses": 42,
  "completed": 38,
  "failed": 2,
  "processing": 2,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Status Codes**:
- `200`: Statistics retrieved successfully
- `500`: Server error

---

## Error Handling

### Error Response Format

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common Error Codes

| Code | Message | Solution |
|------|---------|----------|
| 400 | Invalid file format | Ensure file is in supported format (.txt, .log, .json, .csv, .pdf, .md) |
| 400 | File size exceeds maximum | Reduce file size or increase MAX_FILE_SIZE setting |
| 400 | Invalid URL format | Ensure URL starts with http:// or https:// |
| 404 | Analysis with ID not found | Check analysis ID is correct |
| 500 | Server error | Check server logs and retry |

---

## Rate Limiting

For production deployments, implement rate limiting:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 99
X-RateLimit-Reset: 1705315860
```

---

## Pagination

For endpoints returning multiple results, use limit and offset:

```
GET /api/knowledge-base/search?query=threat&limit=10&offset=0
```

---

## Data Types

### Risk Score
- Range: 0-100
- 0-25: Low risk
- 26-50: Medium risk
- 51-75: High risk
- 76-100: Critical risk

### Analysis Status
- `processing`: Analysis in progress
- `completed`: Analysis finished successfully
- `failed`: Analysis encountered an error

### Log Types
- `system`: System/OS logs
- `application`: Application logs
- `security`: Security event logs
- `web`: Web server logs

---

## Best Practices

1. **Async Operations**: Use the agent analysis endpoint for long-running tasks
2. **Polling**: Poll `/api/results/{analysis_id}` with 2-5 second intervals
3. **Error Handling**: Implement retry logic with exponential backoff
4. **Caching**: Cache knowledge base search results
5. **Batch Processing**: Group multiple analyses to reduce API calls
6. **Logging**: Log all API requests for audit trails

---

## Examples

### Complete File Analysis Workflow

```bash
# 1. Upload and analyze file
RESPONSE=$(curl -X POST http://localhost:8000/api/analyze/file \
  -F "file=@test.txt")

ANALYSIS_ID=$(echo $RESPONSE | jq -r '.analysis_id')
echo "Analysis ID: $ANALYSIS_ID"

# 2. Get results
curl http://localhost:8000/api/results/$ANALYSIS_ID | jq .
```

### Complete Agent Analysis Workflow

```bash
# 1. Start analysis
RESPONSE=$(curl -X POST http://localhost:8000/api/analyze/agent \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Analyze ransomware indicators",
    "analysis_type": "comprehensive"
  }')

ANALYSIS_ID=$(echo $RESPONSE | jq -r '.analysis_id')
echo "Analysis ID: $ANALYSIS_ID"

# 2. Poll for results
while true; do
  RESULT=$(curl http://localhost:8000/api/results/$ANALYSIS_ID)
  STATUS=$(echo $RESULT | jq -r '.status')
  
  if [ "$STATUS" = "completed" ]; then
    echo $RESULT | jq .
    break
  fi
  
  echo "Status: $STATUS - waiting..."
  sleep 2
done
```

---

## OpenAPI/Swagger

Access interactive API documentation at:
```
http://localhost:8000/docs
```

---

**Last Updated**: January 2024
