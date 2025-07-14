# Medical Prediction Agent

A comprehensive medical prediction agent system built with the uAgents framework. This system processes medical images through an external API and returns PDF analysis reports.

## Architecture

### Components

1. **Medical Models** (`medical_models.py`)
   - `MedicalPredictionRequest`: Request model with image data
   - `MedicalPredictionResponse`: Response model with PDF report
   - `HealthRequest`/`HealthResponse`: Health check models

2. **Medical Agent** (`medical_agent.py`)
   - Handles medical prediction requests
   - Forwards images to external API
   - Implements health checks and rate limiting
   - Comprehensive error handling and logging

3. **Medical Client** (`medical_client.py`)
   - Command-line client for sending requests
   - File validation and encoding
   - PDF report saving
   - Health check capabilities

## Features

- **Robust Error Handling**: Comprehensive exception handling with custom error types
- **Rate Limiting**: Built-in quota management to prevent API abuse
- **Health Monitoring**: Health check endpoints for system monitoring
- **File Management**: Automatic cleanup of temporary files
- **Logging**: Detailed logging for debugging and monitoring
- **Security**: Secure handling of API tokens and file processing
- **Async Operations**: Full async/await support for better performance

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Setup Environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Create Directories**:
   ```bash
   mkdir -p /tmp/medical_agent ./reports
   ```

## Configuration

### Environment Variables

- `AGENT_SEED`: Unique seed for agent identity
- `API_ENDPOINT`: External prediction API URL
- `API_TOKEN`: Authorization token for API access
- `PORT`: Agent listening port (default: 8000)
- `TEMP_DIR`: Temporary file storage directory
- `OUTPUT_DIR`: Directory for saving PDF reports
- `TIMEOUT_SECONDS`: Request timeout (default: 300)

## Usage

### 1. Start the Agent

```bash
python medical_agent.py
```

Output:
```
2025-07-14 10:00:00 - medical_agent - INFO - Starting Medical Prediction Agent on port 8000
2025-07-14 10:00:00 - medical_agent - INFO - Agent address: agent1qxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
2025-07-14 10:00:00 - medical_agent - INFO - Initial health check: PASSED
```

### 2. Send Prediction Requests

#### Basic Usage:
```bash
python medical_client.py path/to/image.jpg
```

#### With Patient ID:
```bash
python medical_client.py path/to/image.jpg --patient-id "PATIENT_001"
```

#### Custom Agent Address:
```bash
python medical_client.py path/to/image.jpg --agent-address "agent1qxxxxxxxxxxxx"
```

#### Health Check Only:
```bash
python medical_client.py --health-check --agent-address "agent1qxxxxxxxxxxxx"
```

#### Custom Output Directory:
```bash
python medical_client.py path/to/image.jpg --output-dir ./my_reports
```

### 3. Example Output

Successful prediction:
```
2025-07-14 10:05:00 - medical_client - INFO - Processing image: sample_image.jpg
2025-07-14 10:05:00 - medical_client - INFO - Sending prediction request to agent1qxxxxxxxxxxxx
2025-07-14 10:05:30 - medical_client - INFO - Prediction completed successfully!
2025-07-14 10:05:30 - medical_client - INFO - Prediction ID: 12345678-1234-5678-9012-123456789abc
2025-07-14 10:05:30 - medical_client - INFO - Report saved to: ./reports/sample_image_report_1721030730.pdf
```

## API Integration

### External API Call Flow

1. **Image Processing**:
   - Base64 decode image data
   - Create temporary file
   - Validate file format and size

2. **API Request**:
   ```bash
   curl -X POST \
     -H "Authorization: Bearer ${API_TOKEN}" \
     -F "file=@temp_image.jpg" \
     https://secretai-fetch.scrtlabs.com:23434/predict/breast-density
   ```

3. **Response Handling**:
   - Receive PDF report
   - Encode to base64
   - Clean up temporary files

### Error Handling

The system handles various error scenarios:

- **File Validation Errors**: Invalid format, size, or missing files
- **API Errors**: Network issues, authentication failures, timeouts
- **Processing Errors**: Encoding/decoding failures, disk space issues
- **Rate Limiting**: Automatic quota management

## Monitoring and Health Checks

### Health Check Endpoint

The agent provides health monitoring through the `HealthRequest`/`HealthResponse` protocol:

```python
# Health check includes:
{
    "status": "healthy|unhealthy",
    "agent_name": "Medical Prediction Agent",
    "timestamp": 1721030400,
    "uptime_seconds": 3600
}
```

### Health Check Criteria

- Temporary directory writability
- Required environment variables
- API configuration validity

### Logging

Comprehensive logging at multiple levels:

- **INFO**: Normal operations, request processing
- **WARNING**: Non-critical issues, health check failures
- **ERROR**: Processing errors, API failures
- **DEBUG**: Detailed debugging information

Log files are created in:
- Agent: Console output with structured logging
- Client: `medical_client.log` file

## Security Considerations

1. **API Token Security**: Store tokens in environment variables
2. **File Validation**: Strict validation of uploaded files
3. **Temporary File Cleanup**: Automatic cleanup prevents data leakage
4. **Rate Limiting**: Prevents API abuse and DoS attacks
5. **Input Sanitization**: Validation of all input parameters

## Performance Optimization

1. **Async Operations**: Non-blocking I/O for better throughput
2. **Connection Pooling**: Efficient HTTP client connections
3. **Memory Management**: Streaming file operations for large files
4. **Caching**: Optional caching for frequently requested predictions
5. **Timeout Management**: Configurable timeouts prevent hanging requests

## Testing

### Unit Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=medical_agent --cov-report=html
```

### Integration Tests

```bash
# Test with real API (requires valid token)
python test_integration.py

# Test health checks
python medical_client.py --health-check
```

### Load Testing

```bash
# Send multiple requests
for i in {1..10}; do
    python medical_client.py test_images/sample_$i.jpg &
done
wait
```

## Deployment

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN mkdir -p /tmp/medical_agent

EXPOSE 8000
CMD ["python", "medical_agent.py"]
```

### Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: medical-prediction-agent
spec:
  replicas: 3
  selector:
    matchLabels:
      app: medical-prediction-agent
  template:
    metadata:
      labels:
        app: medical-prediction-agent
    spec:
      containers:
      - name: agent
        image: medical-prediction-agent:latest
        ports:
        - containerPort: 8000
        env:
        - name: API_TOKEN
          valueFrom:
            secretKeyRef:
              name: api-secret
              key: token
```

## Troubleshooting

### Common Issues

1. **"Agent not healthy" errors**:
   - Check temp directory permissions
   - Verify API configuration
   - Check network connectivity

2. **Timeout errors**:
   - Increase `TIMEOUT_SECONDS`
   - Check API endpoint availability
   - Verify image file size

3. **File processing errors**:
   - Validate image format (jpg, png only)
   - Check file size limits (50MB max)
   - Ensure sufficient disk space

4. **Rate limiting**:
   - Check quota settings
   - Reduce request frequency
   - Monitor rate limit windows

### Debug Mode

Enable detailed logging:
```bash
export PYTHONPATH=.
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
exec(open('medical_agent.py').read())
"
```

## Extension Points

### Custom Protocols

Add new protocols for different medical analyses:

```python
# Custom protocol for X-ray analysis
xray_protocol = QuotaProtocol(
    storage_reference=agent.storage,
    name="X-Ray Analysis Protocol",
    version="1.0.0"
)

@xray_protocol.on_message(XRayRequest, replies={XRayResponse})
async def handle_xray_analysis(ctx: Context, sender: str, msg: XRayRequest):
    # Custom X-ray processing logic
    pass
```

### Multiple API Endpoints

Support different medical analysis services:

```python
API_ENDPOINTS = {
    "breast_density": "https://api1.example.com/predict/breast-density",
    "lung_cancer": "https://api2.example.com/predict/lung-cancer",
    "skin_lesion": "https://api3.example.com/predict/skin-lesion"
}
```

### Database Integration

Store prediction history:

```python
import asyncpg

async def store_prediction(prediction_id: str, patient_id: str, result: dict):
    conn = await asyncpg.connect("postgresql://...")
    await conn.execute(
        "INSERT INTO predictions (id, patient_id, result, created_at) VALUES ($1, $2, $3, $4)",
        prediction_id, patient_id, result, datetime.utcnow()
    )
    await conn.close()
```

## Contributing

1. Fork the repository
2. Create feature branches
3. Add comprehensive tests
4. Follow code style guidelines
5. Submit pull requests

## License

This project is licensed under the MIT License. See LICENSE file for details.