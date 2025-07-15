"""
Medical Prediction Agent Implementation
This agent handles medical image prediction requests by forwarding them to an external API
and returning the generated PDF reports.
"""

import os
import time
import uuid
import base64
import asyncio
import logging
from typing import Optional
from enum import Enum

import aiohttp
import aiofiles
from uagents import Agent, Context, Model
from uagents.experimental.quota import QuotaProtocol, RateLimit
from uagents_core.models import ErrorMessage

from models.medical_models import (
    MedicalPredictionRequest,
    MedicalPredictionResponse,
    HealthRequest,
    HealthResponse
)

# Configuration
AGENT_SEED = os.getenv("AGENT_SEED", "secretia-medical-prediction-agent")
AGENT_NAME = os.getenv("AGENT_NAME", "Confidential Medical Prediction Agent (powered by SecretAI)")
AGENT_NETWORK = os.getenv("AGENT_NETWORK", "testnet")
API_ENDPOINT = os.getenv("API_ENDPOINT", "https://secretai-fetch-morai.scrtlabs.com:23434/predict/breast-density")
API_TOKEN = os.getenv("API_TOKEN", "bWFzdGVyQHNjcnRsYWJzLmNvbTpTZWNyZXROZXR3b3JrTWFzdGVyS2V5X18yMDI1")
AGENT_HOST = os.getenv("AGENT_HOST", "localhost")
PORT = int(os.getenv("PORT", "8000"))
TEMP_DIR = os.getenv("TEMP_DIR", "/tmp/medical_agent")

# Ensure temp directory exists
os.makedirs(TEMP_DIR, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Agent initialization
agent = Agent(
    name=AGENT_NAME,
    seed=AGENT_SEED,
    port=PORT,
    readme_path="docs/README.md",
    publish_agent_details=True,
    enable_agent_inspector=True,
    network=AGENT_NETWORK,
    endpoint=f"http://{AGENT_HOST}:{PORT}/submit",
)

# Track agent start time for health checks
agent_start_time = time.time()


class APIError(Exception):
    """Custom exception for API-related errors."""
    pass


class FileProcessingError(Exception):
    """Custom exception for file processing errors."""
    pass


async def call_prediction_api(image_data: str, filename: str) -> bytes:
    """
    Call the external prediction API with image data.
    
    Args:
        image_data: Base64 encoded image data
        filename: Original filename
        
    Returns:
        PDF report data as bytes
        
    Raises:
        APIError: If the API call fails
    """
    try:
        # Decode base64 image data
        image_bytes = base64.b64decode(image_data)
        
        # Create temporary file for the image
        temp_image_path = os.path.join(TEMP_DIR, f"temp_{uuid.uuid4()}_{filename}")
        
        async with aiofiles.open(temp_image_path, 'wb') as f:
            await f.write(image_bytes)
        
        # Prepare the API request
        headers = {
            "Authorization": f"Bearer {API_TOKEN}"
        }
        
        timeout = aiohttp.ClientTimeout(total=300)  # 5 minutes timeout
        
        async with aiohttp.ClientSession(timeout=timeout) as session:
            with open(temp_image_path, 'rb') as file:
                data = aiohttp.FormData()
                data.add_field('file', file, filename=filename)
                
                logger.info(f"Calling prediction API for file: {filename}")
                
                async with session.post(API_ENDPOINT, headers=headers, data=data) as response:
                    if response.status == 200:
                        pdf_content = await response.read()
                        logger.info(f"Successfully received PDF report ({len(pdf_content)} bytes)")
                        return pdf_content
                    else:
                        error_text = await response.text()
                        logger.error(f"API error {response.status}: {error_text}")
                        raise APIError(f"API request failed with status {response.status}: {error_text}")
                        
    except base64.binascii.Error as e:
        raise FileProcessingError(f"Invalid base64 image data: {str(e)}")
    except asyncio.TimeoutError:
        raise APIError("API request timed out")
    except aiohttp.ClientError as e:
        raise APIError(f"Network error: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error in API call: {str(e)}")
        raise APIError(f"Unexpected error: {str(e)}")
    finally:
        # Clean up temporary file
        try:
            if 'temp_image_path' in locals() and os.path.exists(temp_image_path):
                os.remove(temp_image_path)
        except Exception as e:
            logger.warning(f"Failed to clean up temp file {temp_image_path}: {str(e)}")


def agent_is_healthy() -> bool:
    """
    Check if the agent is healthy and ready to process requests.
    
    Returns:
        True if agent is healthy, False otherwise
    """
    try:
        # Check if temp directory is writable
        test_file = os.path.join(TEMP_DIR, f"test_{uuid.uuid4()}.tmp")
        with open(test_file, 'w') as f:
            f.write("test")
        os.remove(test_file)
        
        # Check if we have required environment variables
        if not API_TOKEN or not API_ENDPOINT:
            logger.error("Missing required API configuration")
            return False
            
        return True
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return False


# Medical prediction protocol with rate limiting
medical_protocol = QuotaProtocol(
    storage_reference=agent.storage,
    name="Medical Prediction Protocol",
    version="1.0.0",
    default_rate_limit=RateLimit(window_size_minutes=60, max_requests=10),
)


@medical_protocol.on_message(
    model=MedicalPredictionRequest, 
    replies={MedicalPredictionResponse, ErrorMessage}
)
async def handle_medical_prediction(ctx: Context, sender: str, msg: MedicalPredictionRequest):
    """Handle medical prediction requests."""
    prediction_id = str(uuid.uuid4())
    
    ctx.logger.info(f"Received medical prediction request from {sender}")
    ctx.logger.info(f"Prediction ID: {prediction_id}")
    ctx.logger.info(f"Filename: {msg.filename}")
    ctx.logger.info(f"Patient ID: {msg.patient_id}")
    
    try:
        # Validate image data
        if not msg.image_data:
            await ctx.send(sender, ErrorMessage(error="No image data provided"))
            return
            
        if not msg.filename:
            await ctx.send(sender, ErrorMessage(error="No filename provided"))
            return
        
        # Check file extension
        allowed_extensions = ['.jpg', '.jpeg', '.png']
        file_ext = os.path.splitext(msg.filename.lower())[1]
        if file_ext not in allowed_extensions:
            await ctx.send(sender, ErrorMessage(
                error=f"Unsupported file type: {file_ext}. Allowed types: {', '.join(allowed_extensions)}"
            ))
            return
        
        # Call the prediction API
        ctx.logger.info(f"Processing prediction request {prediction_id}")
        pdf_data = await call_prediction_api(msg.image_data, msg.filename)
        
        # Encode PDF data to base64
        pdf_base64 = base64.b64encode(pdf_data).decode('utf-8')
        
        # Create response
        response = MedicalPredictionResponse(
            report_data=pdf_base64,
            prediction_id=prediction_id,
            status="success",
            metadata={
                "original_filename": msg.filename,
                "patient_id": msg.patient_id,
                "processed_at": time.time(),
                "report_size_bytes": len(pdf_data)
            }
        )
        
        ctx.logger.info(f"Successfully processed prediction {prediction_id}")
        await ctx.send(sender, response)
        
    except FileProcessingError as e:
        ctx.logger.error(f"File processing error for prediction {prediction_id}: {str(e)}")
        await ctx.send(sender, ErrorMessage(error=f"File processing error: {str(e)}"))
        
    except APIError as e:
        ctx.logger.error(f"API error for prediction {prediction_id}: {str(e)}")
        await ctx.send(sender, ErrorMessage(error=f"Prediction service error: {str(e)}"))
        
    except Exception as e:
        ctx.logger.error(f"Unexpected error for prediction {prediction_id}: {str(e)}")
        await ctx.send(sender, ErrorMessage(
            error="An unexpected error occurred while processing your request. Please try again later."
        ))


# Health check protocol
health_protocol = QuotaProtocol(
    storage_reference=agent.storage, 
    name="Health Protocol", 
    version="1.0.0"
)


@health_protocol.on_message(HealthRequest, replies={HealthResponse})
async def handle_health_check(ctx: Context, sender: str, msg: HealthRequest):
    """Handle health check requests."""
    ctx.logger.info(f"Health check requested by {sender}")
    
    is_healthy = agent_is_healthy()
    status = "healthy" if is_healthy else "unhealthy"
    uptime = int(time.time() - agent_start_time)
    
    response = HealthResponse(
        status=status,
        agent_name=AGENT_NAME,
        timestamp=int(time.time()),
        uptime_seconds=uptime
    )
    
    ctx.logger.info(f"Health check result: {status} (uptime: {uptime}s)")
    await ctx.send(sender, response)


# Include protocols
agent.include(medical_protocol, publish_manifest=True)
agent.include(health_protocol, publish_manifest=True)


if __name__ == "__main__":
    logger.info(f"Starting {AGENT_NAME} on port {PORT}")
    logger.info(f"Agent address: {agent.address}")
    logger.info(f"API endpoint: {API_ENDPOINT}")
    logger.info(f"Temp directory: {TEMP_DIR}")
    
    # Health check on startup
    if agent_is_healthy():
        logger.info("Initial health check: PASSED")
    else:
        logger.warning("Initial health check: FAILED - Agent may not function properly")
    
    agent.run()