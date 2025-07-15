# Medical Prediction Agent

**Privacy-Preserving Medical Image Analysis powered by SecretAI and fetch.ai**

## 🏥 What It Does

The Medical Prediction Agent is an intelligent autonomous agent that performs confidential medical image analysis using state-of-the-art AI models. Built on the fetch.ai uAgents framework, it processes medical images (particularly breast density analysis) through SecretAI's privacy-preserving confidential computing platform and returns comprehensive PDF diagnostic reports.

## 🔒 Privacy-First Approach

This agent leverages **SecretAI's confidential computing technology** to ensure that your medical data remains completely private during analysis:

- **Encrypted Processing**: All medical images are processed within secure, encrypted execution environments
- **Zero Data Retention**: No medical data is stored or logged by the agent
- **Confidential Computing**: Analysis happens in trusted execution environments (TEEs) that prevent unauthorized access
- **HIPAA-Ready Architecture**: Designed with healthcare privacy standards in mind

## 🚀 Key Features

### **Automated Medical Analysis**
- Processes medical images (JPEG, PNG formats)
- Specialized in breast density analysis and mammography
- Returns detailed PDF reports with diagnostic insights
- Supports batch processing for multiple images

### **Autonomous Agent Architecture**
- Built on fetch.ai's uAgents framework for reliable, event-driven communication
- Self-managing with built-in health monitoring and error recovery
- Rate-limited to ensure responsible usage (10 requests/hour)
- Scalable and deployable in various environments

### **Developer-Friendly Integration**
- Simple REST-like agent communication protocol
- Multiple client interfaces (CLI, programmatic, batch processing)
- Comprehensive error handling and logging
- Easy integration with existing medical workflows

## 🏗️ How It Works

```mermaid
graph LR
    A[Medical Image] --> B[Client Agent]
    B --> C[Medical Prediction Agent]
    C --> D[SecretAI Platform]
    D --> E[AI/ML Analysis]
    E --> F[PDF Report]
    F --> C
    C --> B
    B --> G[Saved Report]
```

1. **Upload**: Submit medical images through any of the provided client interfaces
2. **Secure Processing**: Images are securely transmitted to the Medical Prediction Agent
3. **Confidential Analysis**: The agent forwards images to SecretAI's encrypted computing environment
4. **AI Inference**: Advanced machine learning models analyze the medical data privately
5. **Report Generation**: Comprehensive PDF reports are generated with diagnostic insights
6. **Secure Delivery**: Reports are returned to you without any data being stored

## 🔧 Agent Capabilities

| Feature | Description |
|---------|-------------|
| **Medical Image Processing** | Handles JPEG and PNG medical images up to reasonable file sizes |
| **Breast Density Analysis** | Specialized AI models for mammography and breast density classification |
| **PDF Report Generation** | Detailed diagnostic reports in professional PDF format |
| **Rate Limiting** | Built-in quota management (10 requests/hour) |
| **Health Monitoring** | Self-diagnostics and health check endpoints |
| **Error Recovery** | Comprehensive error handling with detailed logging |
| **Async Operations** | Non-blocking processing for better performance |

## 🌐 Use Cases

### **Healthcare Providers**
- Integrate AI-powered diagnostics into existing medical workflows
- Provide rapid preliminary analysis for medical imaging
- Support radiologists with second-opinion analysis
- Enable telemedicine applications with instant diagnostic support

### **Medical Research**
- Process large datasets of medical images for research studies
- Maintain patient privacy while conducting population health studies
- Enable collaborative research across institutions
- Support clinical trials with automated image analysis

### **Healthcare Technology Companies**
- Build medical applications with embedded AI diagnostics
- Develop patient-facing health monitoring tools
- Create medical education platforms with real diagnostic examples
- Integrate into existing EMR and PACS systems

## 📋 Supported Medical Imaging

- **Primary**: Mammography images for breast density analysis
- **Formats**: JPEG (.jpg, .jpeg), PNG (.png)
- **Future Support**: Additional imaging modalities and diagnostic categories planned

## 🛡️ Security & Compliance

- **End-to-End Encryption**: All data transmission is encrypted using TLS 1.3
- **Bearer Token Authentication**: Secure API access control
- **Input Validation**: Comprehensive validation of all uploaded content
- **No Data Persistence**: No medical data is stored permanently
- **Audit Logging**: Complete audit trails for compliance requirements
- **Confidential Computing**: Processing in secure enclaves prevents data exposure

## 🚀 Getting Started

### Prerequisites
- Python 3.13 or higher
- uAgents framework installed (`pip install uagents`)
- Medical images in JPEG or PNG format

### Quick Test with CLI

The easiest way to test the agent is using the provided CLI tool:

```bash
# Basic usage - analyze a medical image
python cli.py images/sample_A1.jpg --agent-address agent1qg8acfwlmx5568rneaqdt4yprh7l827muyqpry4wmvd8xp9yfydk2h555um

# With patient ID for tracking
python cli.py mammogram.jpg --agent-address agent1qg8acfwlmx5568rneaqdt4yprh7l827muyqpry4wmvd8xp9yfydk2h555um --patient-id "PATIENT_001"

# Custom output directory
python cli.py chest_scan.png --agent-address agent1qg8acfwlmx5568rneaqdt4yprh7l827muyqpry4wmvd8xp9yfydk2h555um --output-dir ./medical_reports

# Health check only
python cli.py --health-check --agent-address agent1qg8acfwlmx5568rneaqdt4yprh7l827muyqpry4wmvd8xp9yfydk2h555um

# With custom timeout (10 minutes)
python cli.py large_image.jpg --agent-address agent1qg8acfwlmx5568rneaqdt4yprh7l827muyqpry4wmvd8xp9yfydk2h555um --timeout 600
```

**Expected Output:**
```
Processing image: images/sample_A1.jpg
INFO: Sending prediction request for: images/sample_A1.jpg
INFO: Success! Report saved to: ./reports/sample_A1_report_844a437a_1642089123.pdf
✅ Success! Report saved to: ./reports/sample_A1_report_844a437a_1642089123.pdf
```

### Building Your Own Client

Here's how to create a custom client agent to interact with the Medical Prediction Agent:

#### 1. Basic Client Implementation

```python
#!/usr/bin/env python3
import os
import base64
import time
import asyncio
from pathlib import Path
from uagents import Agent, Context
from uagents_core.models import ErrorMessage

# Import the medical models
from models.medical_models import (
    MedicalPredictionRequest,
    MedicalPredictionResponse,
    HealthRequest,
    HealthResponse
)

# Configuration
MEDICAL_AGENT_ADDRESS = "agent1qg8acfwlmx5568rneaqdt4yprh7l827muyqpry4wmvd8xp9yfydk2h555um"
CLIENT_PORT = 8001

# Create your client agent
client_agent = Agent(
    name="my-medical-client",
    seed="my-unique-seed-123",
    port=CLIENT_PORT,
    endpoint=f"http://localhost:{CLIENT_PORT}/submit"
)

def encode_image_to_base64(file_path: str) -> str:
    """Encode image file to base64 string."""
    with open(file_path, 'rb') as f:
        image_data = f.read()
    return base64.b64encode(image_data).decode('utf-8')

@client_agent.on_event("startup")
async def send_prediction_request(ctx: Context):
    """Send a medical prediction request on startup."""
    try:
        # Path to your medical image
        image_path = "path/to/your/medical_image.jpg"
        
        # Encode the image
        image_base64 = encode_image_to_base64(image_path)
        
        # Create the request
        request = MedicalPredictionRequest(
            image_data=image_base64,
            filename=os.path.basename(image_path),
            patient_id="PATIENT_123",  # Optional
            metadata={
                "client_name": "my-medical-client",
                "request_time": time.time(),
                "notes": "Routine screening"
            }
        )
        
        # Send to the medical agent
        await ctx.send(MEDICAL_AGENT_ADDRESS, request)
        ctx.logger.info(f"Sent prediction request for: {image_path}")
        
    except Exception as e:
        ctx.logger.error(f"Failed to send request: {str(e)}")

@client_agent.on_message(MedicalPredictionResponse)
async def handle_prediction_response(ctx: Context, sender: str, msg: MedicalPredictionResponse):
    """Handle the prediction response."""
    ctx.logger.info(f"Received prediction response:")
    ctx.logger.info(f"  Prediction ID: {msg.prediction_id}")
    ctx.logger.info(f"  Status: {msg.status}")
    
    if msg.confidence_score:
        ctx.logger.info(f"  Confidence: {msg.confidence_score:.2f}")
    
    try:
        # Decode and save the PDF report
        pdf_bytes = base64.b64decode(msg.report_data)
        
        # Create output filename
        output_filename = f"medical_report_{msg.prediction_id[:8]}.pdf"
        output_path = f"./reports/{output_filename}"
        
        # Ensure output directory exists
        os.makedirs("./reports", exist_ok=True)
        
        # Save the PDF file
        with open(output_path, 'wb') as f:
            f.write(pdf_bytes)
        
        ctx.logger.info(f"✅ Report saved successfully: {output_path}")
        
        # Log additional metadata
        if msg.metadata:
            if "report_size_bytes" in msg.metadata:
                size_mb = msg.metadata["report_size_bytes"] / (1024 * 1024)
                ctx.logger.info(f"   Report size: {size_mb:.2f} MB")
            
            if "patient_id" in msg.metadata:
                ctx.logger.info(f"   Patient ID: {msg.metadata['patient_id']}")
    
    except Exception as e:
        ctx.logger.error(f"Failed to save PDF: {str(e)}")

@client_agent.on_message(ErrorMessage)
async def handle_error(ctx: Context, sender: str, msg: ErrorMessage):
    """Handle error responses."""
    ctx.logger.error(f"❌ Error from medical agent: {msg.error}")

@client_agent.on_message(HealthResponse)
async def handle_health_response(ctx: Context, sender: str, msg: HealthResponse):
    """Handle health check responses."""
    ctx.logger.info(f"Health check result: {msg.status}")
    ctx.logger.info(f"Agent uptime: {msg.uptime_seconds} seconds")

if __name__ == "__main__":
    print(f"Starting medical client agent...")
    print(f"Target medical agent: {MEDICAL_AGENT_ADDRESS}")
    client_agent.run()
```

#### 2. Batch Processing Client

```python
import asyncio
from typing import List

class BatchMedicalClient:
    def __init__(self, agent_address: str):
        self.agent_address = agent_address
        self.client = Agent(
            name="batch-medical-client",
            seed=f"batch-client-{int(time.time())}",
            port=8002
        )
        self.results = {}
        
    async def process_images(self, image_paths: List[str], patient_ids: List[str] = None):
        """Process multiple images in batch."""
        
        @self.client.on_event("startup")
        async def send_batch_requests(ctx: Context):
            for i, image_path in enumerate(image_paths):
                try:
                    image_base64 = encode_image_to_base64(image_path)
                    patient_id = patient_ids[i] if patient_ids and i < len(patient_ids) else None
                    
                    request = MedicalPredictionRequest(
                        image_data=image_base64,
                        filename=os.path.basename(image_path),
                        patient_id=patient_id,
                        metadata={"batch_index": i, "original_path": image_path}
                    )
                    
                    await ctx.send(self.agent_address, request)
                    ctx.logger.info(f"Sent request {i+1}/{len(image_paths)}: {image_path}")
                    
                    # Small delay between requests to respect rate limits
                    await asyncio.sleep(2)
                    
                except Exception as e:
                    ctx.logger.error(f"Failed to process {image_path}: {str(e)}")
        
        @self.client.on_message(MedicalPredictionResponse)
        async def handle_batch_response(ctx: Context, sender: str, msg: MedicalPredictionResponse):
            batch_index = msg.metadata.get("batch_index", "unknown")
            self.results[msg.prediction_id] = {
                "status": msg.status,
                "filename": msg.metadata.get("original_filename", "unknown"),
                "report_path": f"./reports/batch_report_{msg.prediction_id[:8]}.pdf"
            }
            
            # Save PDF
            pdf_bytes = base64.b64decode(msg.report_data)
            os.makedirs("./reports", exist_ok=True)
            with open(self.results[msg.prediction_id]["report_path"], 'wb') as f:
                f.write(pdf_bytes)
            
            ctx.logger.info(f"✅ Batch item {batch_index} completed: {self.results[msg.prediction_id]['report_path']}")
        
        # Run the client
        await self.client.run_async()

# Usage
async def main():
    batch_client = BatchMedicalClient("agent1qg8acfwlmx5568rneaqdt4yprh7l827muyqpry4wmvd8xp9yfydk2h555um")
    
    image_files = [
        "images/mammogram_1.jpg",
        "images/mammogram_2.png",
        "images/mammogram_3.jpg"
    ]
    
    patient_ids = ["PATIENT_001", "PATIENT_002", "PATIENT_003"]
    
    await batch_client.process_images(image_files, patient_ids)

# Run batch processing
if __name__ == "__main__":
    ### Common Usage Patterns

#### Research Workflow
```python
# Process a dataset of medical images for research
research_images = [
    "dataset/control_group/image_001.jpg",
    "dataset/control_group/image_002.jpg", 
    "dataset/test_group/image_003.jpg"
]

for image_path in research_images:
    # Extract metadata from filename/path
    group = "control" if "control_group" in image_path else "test"
    image_id = Path(image_path).stem
    
    request = MedicalPredictionRequest(
        image_data=encode_image_to_base64(image_path),
        filename=os.path.basename(image_path),
        patient_id=f"RESEARCH_{image_id}",
        metadata={
            "study_group": group,
            "researcher": "Dr. Smith",
            "study_id": "BREAST_DENSITY_2025"
        }
    )
    
    await ctx.send(medical_agent_address, request)
```

#### Clinical Integration
```python
# Integration with existing medical workflow
def process_patient_mammogram(patient_record, image_path):
    """Process mammogram as part of patient workflow."""
    
    request = MedicalPredictionRequest(
        image_data=encode_image_to_base64(image_path),
        filename=f"mammogram_{patient_record['id']}.jpg",
        patient_id=patient_record['id'],
        metadata={
            "patient_age": patient_record['age'],
            "referring_physician": patient_record['doctor'],
            "examination_date": patient_record['exam_date'],
            "medical_record_number": patient_record['mrn'],
            "facility_id": "HOSPITAL_MAIN_CAMPUS"
        }
    )
    
    return request
```

### CLI Command Reference

```bash
# Basic commands
python cli.py <image_path> --agent-address <agent_address>

# Optional parameters
--patient-id TEXT        # Patient identifier for tracking
--output-dir PATH        # Directory to save PDF reports (default: ./reports)
--timeout INTEGER        # Request timeout in seconds (default: 300)
--health-check          # Perform health check only (no image required)

# Examples with all options
python cli.py mammogram.jpg \
    --agent-address agent1qg8acfwlmx5568rneaqdt4yprh7l827muyqpry4wmvd8xp9yfydk2h555um \
    --patient-id "PATIENT_001" \
    --output-dir "./medical_reports" \
    --timeout 600

# Health check
python cli.py --health-check \
    --agent-address agent1qg8acfwlmx5568rneaqdt4yprh7l827muyqpry4wmvd8xp9yfydk2h555um
```

### Troubleshooting

#### Common Issues and Solutions

**1. Agent Not Responding**
```bash
# First, check if agent is healthy
python cli.py --health-check --agent-address <agent_address>

# If unhealthy, check agent logs
# Agent should show startup logs like:
# INFO: Starting Medical Prediction Agent on port 8000
# INFO: Agent address: agent1qg8acfwlmx5568rneaqdt4yprh7l827muyqpry4wmvd8xp9yfydk2h555um
```

**2. File Format Errors**
```bash
# Error: Unsupported file type: .gif. Allowed types: .jpg, .jpeg, .png
# Solution: Convert your image to supported format
convert medical_image.gif medical_image.jpg
python cli.py medical_image.jpg --agent-address <agent_address>
```

**3. Rate Limit Exceeded**
```bash
# Error: Rate limit exceeded. Please wait before sending more requests.
# Solution: Wait for the rate limit window to reset (1 hour)
# Or implement delays between requests:

for image in images:
    python cli.py $image --agent-address <agent_address>
    sleep 360  # Wait 6 minutes between requests
```

**4. Timeout Issues**
```bash
# For large images or slow networks, increase timeout
python cli.py large_mammogram.jpg \
    --agent-address <agent_address> \
    --timeout 900  # 15 minutes
```

**5. Network Connection Issues**
```bash
# Check if you can reach the agent
curl -v http://localhost:8000/  # If running locally

# For remote agents, ensure firewall allows connection
# Check agent logs for "Starting server on http://0.0.0.0:8000"
```

#### Expected Response Times
- **Small images (< 1MB)**: 30-60 seconds
- **Medium images (1-5MB)**: 60-120 seconds  
- **Large images (> 5MB)**: 120-300 seconds
- **Health checks**: < 5 seconds

#### Status Codes and Meanings
- **"success"**: Analysis completed successfully, PDF report generated
- **"processing"**: Analysis in progress (intermediate status)
- **"error"**: Analysis failed, check error message for details
- **"rate_limited"**: Too many requests, wait before retrying
```

#### 3. Health Check Client

```python
async def check_agent_health(agent_address: str) -> bool:
    """Simple health check function."""
    health_client = Agent(
        name="health-checker",
        seed=f"health-{int(time.time())}",
        port=0  # Auto-assign port
    )
    
    is_healthy = False
    
    @health_client.on_event("startup")
    async def send_health_check(ctx: Context):
        await ctx.send(agent_address, HealthRequest())
    
    @health_client.on_message(HealthResponse)
    async def handle_health_response(ctx: Context, sender: str, msg: HealthResponse):
        nonlocal is_healthy
        is_healthy = (msg.status == "healthy")
        ctx.logger.info(f"Agent health: {msg.status}")
        ctx.logger.info(f"Uptime: {msg.uptime_seconds} seconds")
    
    # Run health check with timeout
    task = asyncio.create_task(health_client.run_async())
    
    try:
        await asyncio.wait_for(asyncio.sleep(10), timeout=30)  # Wait up to 30 seconds
    except asyncio.TimeoutError:
        pass
    finally:
        task.cancel()
    
    return is_healthy

# Usage
async def main():
    agent_address = "agent1qg8acfwlmx5568rneaqdt4yprh7l827muyqpry4wmvd8xp9yfydk2h555um"
    healthy = await check_agent_health(agent_address)
    print(f"Agent is {'healthy' if healthy else 'not responding'}")

asyncio.run(main())
```

## 📊 Performance & Reliability

- **Processing Time**: Typical analysis completes in 30-120 seconds
- **Uptime**: Designed for 99.9% availability
- **Rate Limits**: 10 requests per hour per client (configurable)
- **Timeout Handling**: Graceful handling of long-running analyses
- **Error Recovery**: Automatic retry mechanisms for transient failures

## 🌟 Why Choose This Agent?

### **Privacy-First**
Unlike traditional cloud-based medical AI services, this agent ensures your medical data never leaves a secure, encrypted environment.

### **Production-Ready**
Built with enterprise-grade reliability, comprehensive error handling, and monitoring capabilities.

### **Open Architecture**
Based on fetch.ai's open agent framework, allowing for easy customization and integration.

### **Cutting-Edge AI**
Powered by state-of-the-art machine learning models specifically trained for medical image analysis.

### **Developer-Friendly**
Simple APIs, comprehensive documentation, and multiple integration options.

## 🔮 Roadmap

- **Additional Imaging Modalities**: X-rays, CT scans, MRI analysis
- **Multi-Language Support**: API documentation and error messages in multiple languages
- **Enhanced AI Models**: Improved accuracy and additional diagnostic categories
- **Real-Time Processing**: Faster analysis through optimized model architectures
- **Integration Plugins**: Direct plugins for popular EMR and PACS systems

## 📞 Support & Contact

- **Documentation**: Full technical documentation available in the repository
- **Issues**: Report bugs and feature requests via GitHub Issues
- **Integration Support**: Contact the development team for enterprise integration assistance
- **Privacy Questions**: Reach out regarding compliance and privacy certifications

## 🏷️ Tags

`medical-ai` `healthcare` `confidential-computing` `fetch-ai` `uagents` `medical-imaging` `breast-density` `mammography` `privacy-preserving` `autonomous-agents` `diagnostic-ai`

---

**Important**: This agent is designed for research and development purposes. For clinical use, please ensure compliance with local healthcare regulations and obtain appropriate medical device certifications.