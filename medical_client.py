#!/usr/bin/env python3
"""
Medical Prediction Client - uAgents Pattern
This client follows the standard uAgents pattern for agent-to-agent communication.
"""

import os
import base64
import time
import sys
from pathlib import Path
from typing import List

from uagents import Agent, Context
from uagents_core.models import ErrorMessage

from models.medical_models import (
    MedicalPredictionRequest,
    MedicalPredictionResponse,
    HealthRequest,
    HealthResponse
)

# Configuration
MEDICAL_AGENT_ADDRESS = "{{ .Agent.Address }}"  # Replace with actual agent address
CLIENT_SEED = "medical-client-seed-2025"
CLIENT_PORT = 8001

# Image files to process (replace with your actual image paths)
image_files = [
    "images/sample_A1.jpg",
    "images/sample_B2.png", 
    "images/chest_xray.jpg",
]

# Patient IDs corresponding to the images (optional)
patient_ids = [
    "PATIENT_001",
    "PATIENT_002", 
    "PATIENT_003",
]

# Output directory for PDF reports
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./reports")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Create the client agent
agent = Agent(
    name="medical-prediction-client",
    seed=CLIENT_SEED,
    port=CLIENT_PORT,
    endpoint=f"http://localhost:{CLIENT_PORT}/submit"
)


def encode_image_to_base64(file_path: str) -> str:
    """
    Encode image file to base64 string.
    
    Args:
        file_path: Path to the image file
        
    Returns:
        Base64 encoded string
        
    Raises:
        Exception: If encoding fails
    """
    try:
        with open(file_path, 'rb') as f:
            image_data = f.read()
        return base64.b64encode(image_data).decode('utf-8')
    except Exception as e:
        raise Exception(f"Failed to encode image {file_path}: {str(e)}")


def validate_image_file(file_path: str) -> bool:
    """
    Validate that the image file exists and has correct format.
    
    Args:
        file_path: Path to the image file
        
    Returns:
        True if valid, False otherwise
    """
    if not os.path.exists(file_path):
        return False
    
    allowed_extensions = ['.jpg', '.jpeg', '.png']
    file_ext = Path(file_path).suffix.lower()
    return file_ext in allowed_extensions


def save_pdf_report(pdf_data: str, original_filename: str, prediction_id: str) -> str:
    """
    Save base64 encoded PDF data to file.
    
    Args:
        pdf_data: Base64 encoded PDF data
        original_filename: Original image filename
        prediction_id: Unique prediction identifier
        
    Returns:
        Path to saved PDF file
    """
    try:
        pdf_bytes = base64.b64decode(pdf_data)
        
        # Create output filename
        base_name = Path(original_filename).stem
        timestamp = int(time.time())
        pdf_filename = f"{base_name}_report_{prediction_id[:8]}_{timestamp}.pdf"
        output_path = os.path.join(OUTPUT_DIR, pdf_filename)
        
        # Save PDF file
        with open(output_path, 'wb') as f:
            f.write(pdf_bytes)
        
        return output_path
    except Exception as e:
        raise Exception(f"Failed to save PDF report: {str(e)}")


@agent.on_event("startup")
async def send_health_check_and_requests(ctx: Context):
    """
    Send health check first, then send prediction requests for all images.
    """
    ctx.logger.info("Medical Prediction Client starting up...")
    ctx.logger.info(f"Target agent address: {MEDICAL_AGENT_ADDRESS}")
    
    # First, send a health check
    ctx.logger.info("Sending health check to medical agent...")
    await ctx.send(MEDICAL_AGENT_ADDRESS, HealthRequest())
    
    # Wait a moment for health check response
    import asyncio
    await asyncio.sleep(2)
    
    # Send prediction requests for each image
    ctx.logger.info(f"Processing {len(image_files)} image files...")
    
    for i, image_path in enumerate(image_files):
        try:
            # Validate image file
            if not validate_image_file(image_path):
                ctx.logger.error(f"Invalid or missing image file: {image_path}")
                continue
            
            # Encode image to base64
            ctx.logger.info(f"Encoding image: {image_path}")
            image_data = encode_image_to_base64(image_path)
            
            # Get patient ID if available
            patient_id = patient_ids[i] if i < len(patient_ids) else None
            
            # Create and send prediction request
            request = MedicalPredictionRequest(
                image_data=image_data,
                filename=os.path.basename(image_path),
                patient_id=patient_id,
                metadata={
                    "client_name": "medical-prediction-client",
                    "request_time": time.time(),
                    "original_path": image_path
                }
            )
            
            await ctx.send(MEDICAL_AGENT_ADDRESS, request)
            ctx.logger.info(f"Sent prediction request for: {image_path}")
            
            if patient_id:
                ctx.logger.info(f"  Patient ID: {patient_id}")
            
        except Exception as e:
            ctx.logger.error(f"Failed to process image {image_path}: {str(e)}")
    
    ctx.logger.info("All prediction requests sent!")


@agent.on_message(HealthResponse)
async def handle_health_response(ctx: Context, sender: str, msg: HealthResponse):
    """Handle health check response from the medical agent."""
    ctx.logger.info(f"Received health response from {sender}:")
    ctx.logger.info(f"  Status: {msg.status}")
    ctx.logger.info(f"  Agent: {msg.agent_name}")
    ctx.logger.info(f"  Timestamp: {msg.timestamp}")
    
    if msg.uptime_seconds is not None:
        ctx.logger.info(f"  Uptime: {msg.uptime_seconds} seconds")
    
    if msg.status == "healthy":
        ctx.logger.info("✅ Medical agent is healthy and ready!")
    else:
        ctx.logger.warning("⚠️  Medical agent reported unhealthy status")


@agent.on_message(MedicalPredictionResponse)
async def handle_prediction_response(ctx: Context, sender: str, msg: MedicalPredictionResponse):
    """Handle prediction response from the medical agent."""
    ctx.logger.info(f"Received prediction response from {sender}:")
    ctx.logger.info(f"  Prediction ID: {msg.prediction_id}")
    ctx.logger.info(f"  Status: {msg.status}")
    
    if msg.confidence_score is not None:
        ctx.logger.info(f"  Confidence Score: {msg.confidence_score:.2f}")
    
    try:
        # Extract original filename from metadata
        original_filename = "unknown"
        if msg.metadata and "original_filename" in msg.metadata:
            original_filename = msg.metadata["original_filename"]
        
        # Save the PDF report
        output_path = save_pdf_report(
            msg.report_data, 
            original_filename, 
            msg.prediction_id
        )
        
        ctx.logger.info(f"✅ PDF report saved successfully!")
        ctx.logger.info(f"   File: {output_path}")
        
        # Log additional metadata if available
        if msg.metadata:
            if "report_size_bytes" in msg.metadata:
                size_mb = msg.metadata["report_size_bytes"] / (1024 * 1024)
                ctx.logger.info(f"   Size: {size_mb:.2f} MB")
            
            if "patient_id" in msg.metadata and msg.metadata["patient_id"]:
                ctx.logger.info(f"   Patient ID: {msg.metadata['patient_id']}")
            
            if "processed_at" in msg.metadata:
                processed_time = time.time() - msg.metadata["processed_at"]
                ctx.logger.info(f"   Processing completed {processed_time:.1f} seconds ago")
    
    except Exception as e:
        ctx.logger.error(f"Failed to save PDF report: {str(e)}")


@agent.on_message(ErrorMessage)
async def handle_error_response(ctx: Context, sender: str, msg: ErrorMessage):
    """Handle error response from the medical agent."""
    ctx.logger.error(f"❌ Received error from {sender}:")
    ctx.logger.error(f"   Error: {msg.error}")


def print_usage_info():
    """Print usage information for the client."""
    print("=" * 60)
    print("Medical Prediction Client - uAgents Pattern")
    print("=" * 60)
    print(f"Agent Address: {agent.address}")
    print(f"Target Agent: {MEDICAL_AGENT_ADDRESS}")
    print(f"Output Directory: {OUTPUT_DIR}")
    print(f"Images to process: {len(image_files)}")
    
    for i, img_path in enumerate(image_files):
        patient_id = patient_ids[i] if i < len(patient_ids) else "N/A"
        status = "✅ Found" if os.path.exists(img_path) else "❌ Missing"
        print(f"  {i+1}. {img_path} (Patient: {patient_id}) - {status}")
    
    print("\nThe client will:")
    print("1. Send a health check to the medical agent")
    print("2. Process each image file and send prediction requests")
    print("3. Save received PDF reports to the output directory")
    print("4. Log all responses and errors")
    print("\nPress Ctrl+C to stop the client")
    print("=" * 60)


if __name__ == "__main__":
    # Validate configuration
    if MEDICAL_AGENT_ADDRESS == "{{ .Agent.Address }}":
        print("❌ Error: Please replace MEDICAL_AGENT_ADDRESS with the actual agent address")
        print("   Example: MEDICAL_AGENT_ADDRESS = 'agent1qxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'")
        sys.exit(1)
    
    # Check if any image files exist
    existing_files = [f for f in image_files if os.path.exists(f)]
    if not existing_files:
        print("❌ Error: No image files found!")
        print("   Please update the 'image_files' list with valid image paths")
        print("   Supported formats: .jpg, .jpeg, .png")
        sys.exit(1)
    
    # Print usage information
    print_usage_info()
    
    try:
        # Run the agent
        agent.run()
    except KeyboardInterrupt:
        print("\n👋 Client stopped by user")
    except Exception as e:
        print(f"\n❌ Client error: {str(e)}")
        sys.exit(1)