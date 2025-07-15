#!/usr/bin/env python3
"""
Command Line Wrapper for Medical Prediction Client
This provides a convenient CLI interface while still using the uAgents pattern internally.
"""

import os
import sys
import argparse
import tempfile
import shutil
import time
import asyncio
from pathlib import Path

from uagents import Agent, Context
from uagents_core.models import ErrorMessage

from models.medical_models import (
    MedicalPredictionRequest,
    MedicalPredictionResponse,
    HealthRequest,
    HealthResponse
)

AGENT_SEED = os.getenv("AGENT_SEED", f"medical-client-{int(time.time())}")
AGENT_NAME = os.getenv("AGENT_NAME", "Medical Prediction Agent")
PORT = int(os.getenv("PORT", "8008"))
CLIENT_HOST = os.getenv("CLIENT_HOST", "localhost")


class CLIClient:
    """CLI wrapper that uses uAgents pattern internally."""
    
    def __init__(self, agent_address: str, image_path: str, patient_id: str = None, output_dir: str = "./reports"):
        self.agent_address = agent_address
        self.image_path = image_path
        self.patient_id = patient_id
        self.output_dir = output_dir
        self.response_received = False
        self.success = False
        self.error_message = None
        self.result_path = None
        
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        # Create agent with unique port
        self.agent = Agent(
            name="secretai-fetch-agent-cli",
            seed=f"cli-client-{int(time.time())}",
            port=PORT,
            endpoint=f"http://{CLIENT_HOST}:{PORT}/submit"
        )
        
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup message handlers for the agent."""
        
        @self.agent.on_event("startup")
        async def send_request(ctx: Context):
            """Send the prediction request."""
            try:
                # Validate and encode image
                if not os.path.exists(self.image_path):
                    raise Exception(f"Image file not found: {self.image_path}")
                
                # Check file extension
                allowed_extensions = ['.jpg', '.jpeg', '.png']
                file_ext = Path(self.image_path).suffix.lower()
                if file_ext not in allowed_extensions:
                    raise Exception(f"Unsupported file type: {file_ext}. Allowed: {', '.join(allowed_extensions)}")
                
                # Encode image
                with open(self.image_path, 'rb') as f:
                    image_data = f.read()
                
                import base64
                image_base64 = base64.b64encode(image_data).decode('utf-8')
                
                # Create request
                request = MedicalPredictionRequest(
                    image_data=image_base64,
                    filename=os.path.basename(self.image_path),
                    patient_id=self.patient_id,
                    metadata={
                        "client_type": "cli",
                        "request_time": time.time()
                    }
                )
                
                ctx.logger.info(f"Sending prediction request for: {self.image_path}")
                await ctx.send(self.agent_address, request)
                
            except Exception as e:
                self.error_message = str(e)
                self.response_received = True
        
        @self.agent.on_message(MedicalPredictionResponse)
        async def handle_response(ctx: Context, sender: str, msg: MedicalPredictionResponse):
            """Handle prediction response."""
            try:
                # Save PDF report
                import base64
                pdf_bytes = base64.b64decode(msg.report_data)
                
                # Create output filename
                base_name = Path(self.image_path).stem
                timestamp = int(time.time())
                pdf_filename = f"{base_name}_report_{msg.prediction_id[:8]}_{timestamp}.pdf"
                output_path = os.path.join(self.output_dir, pdf_filename)
                
                with open(output_path, 'wb') as f:
                    f.write(pdf_bytes)
                
                self.result_path = output_path
                self.success = True
                
                ctx.logger.info(f"Success! Report saved to: {output_path}")
                
            except Exception as e:
                self.error_message = f"Failed to save report: {str(e)}"
            
            self.response_received = True
        
        @self.agent.on_message(ErrorMessage)
        async def handle_error(ctx: Context, sender: str, msg: ErrorMessage):
            """Handle error response."""
            self.error_message = msg.error
            self.response_received = True
    
    async def run_request(self, timeout: int = 300):
        """Run the request and wait for response."""
        # Start agent in background
        agent_task = asyncio.create_task(self.agent.run_async())
        
        try:
            # Wait for response with timeout
            start_time = time.time()
            while not self.response_received and (time.time() - start_time) < timeout:
                await asyncio.sleep(0.1)
            
            if not self.response_received:
                raise Exception(f"Request timed out after {timeout} seconds")
            
            if self.error_message:
                raise Exception(self.error_message)
            
            return self.result_path
            
        finally:
            # Stop the agent
            agent_task.cancel()
            try:
                await agent_task
            except asyncio.CancelledError:
                pass


async def health_check(agent_address: str, timeout: int = 30):
    """Perform health check on the medical agent."""
    
    class HealthChecker:
        def __init__(self):
            self.response_received = False
            self.is_healthy = False
            self.error_message = None
            
            self.agent = Agent(
                name="health-checker",
                seed=f"health-check-{int(time.time())}",
                port=0,
            )
            
            @self.agent.on_event("startup")
            async def send_health_check(ctx: Context):
                ctx.logger.info("Sending health check...")
                await ctx.send(agent_address, HealthRequest())
            
            @self.agent.on_message(HealthResponse)
            async def handle_health_response(ctx: Context, sender: str, msg: HealthResponse):
                self.is_healthy = (msg.status == "healthy")
                self.response_received = True
                ctx.logger.info(f"Health status: {msg.status}")
            
            @self.agent.on_message(ErrorMessage)
            async def handle_error(ctx: Context, sender: str, msg: ErrorMessage):
                self.error_message = msg.error
                self.response_received = True
    
    checker = HealthChecker()
    agent_task = asyncio.create_task(checker.agent.run_async())
    
    try:
        start_time = time.time()
        while not checker.response_received and (time.time() - start_time) < timeout:
            await asyncio.sleep(0.1)
        
        if not checker.response_received:
            raise Exception("Health check timed out")
        
        if checker.error_message:
            raise Exception(checker.error_message)
        
        return checker.is_healthy
        
    finally:
        agent_task.cancel()
        try:
            await agent_task
        except asyncio.CancelledError:
            pass


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="Medical Prediction CLI Client",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s image.jpg
  %(prog)s image.jpg --patient-id PATIENT_001
  %(prog)s image.jpg --agent-address agent1qxxxx... --output-dir ./reports
  %(prog)s --health-check --agent-address agent1qxxxx...
        """
    )
    
    parser.add_argument(
        "image_path",
        nargs="?",
        help="Path to the image file to analyze"
    )
    
    parser.add_argument(
        "--agent-address",
        required=True,
        help="Address of the medical prediction agent"
    )
    
    parser.add_argument(
        "--patient-id",
        help="Optional patient identifier"
    )
    
    parser.add_argument(
        "--output-dir",
        default="./reports",
        help="Directory to save PDF reports (default: ./reports)"
    )
    
    parser.add_argument(
        "--health-check",
        action="store_true",
        help="Perform health check only"
    )
    
    parser.add_argument(
        "--timeout",
        type=int,
        default=300,
        help="Request timeout in seconds (default: 300)"
    )
    
    args = parser.parse_args()
    
    async def run_cli():
        try:
            if args.health_check:
                print("Performing health check...")
                is_healthy = await health_check(args.agent_address, args.timeout)
                if is_healthy:
                    print("✅ Agent is healthy!")
                    return 0
                else:
                    print("❌ Agent is not healthy!")
                    return 1
            
            if not args.image_path:
                print("❌ Error: Image path is required for prediction requests")
                parser.print_help()
                return 1
            
            print(f"Processing image: {args.image_path}")
            if args.patient_id:
                print(f"Patient ID: {args.patient_id}")
            
            # Create and run client
            client = CLIClient(
                agent_address=args.agent_address,
                image_path=args.image_path,
                patient_id=args.patient_id,
                output_dir=args.output_dir
            )
            
            result_path = await client.run_request(args.timeout)
            
            if result_path:
                print(f"✅ Success! Report saved to: {result_path}")
                return 0
            else:
                print("❌ Request failed with no result")
                return 1
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return 1
    
    # Run the async function
    try:
        exit_code = asyncio.run(run_cli())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n👋 Interrupted by user")
        sys.exit(1)


if __name__ == "__main__":
    main()