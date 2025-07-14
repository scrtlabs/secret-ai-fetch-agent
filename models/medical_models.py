"""
Medical Prediction Request and Response Models
This module defines the data models for medical prediction requests and responses.
"""

import base64
from typing import Optional
from uagents import Model


class MedicalPredictionRequest(Model):
    """
    Model for medical prediction requests containing image data.
    
    Attributes:
        image_data: Base64 encoded image data (jpg, png)
        filename: Original filename of the image
        patient_id: Optional patient identifier
        metadata: Optional additional metadata for the request
    """
    image_data: str  # Base64 encoded image data
    filename: str
    patient_id: Optional[str] = None
    metadata: Optional[dict] = None


class MedicalPredictionResponse(Model):
    """
    Model for medical prediction responses containing the analysis report.
    
    Attributes:
        report_data: Base64 encoded PDF report data
        prediction_id: Unique identifier for this prediction
        status: Status of the prediction (success, error, etc.)
        confidence_score: Optional confidence score of the prediction
        metadata: Optional additional metadata for the response
    """
    report_data: str  # Base64 encoded PDF data
    prediction_id: str
    status: str
    confidence_score: Optional[float] = None
    metadata: Optional[dict] = None


class HealthRequest(Model):
    """Model for health check requests."""
    pass


class HealthResponse(Model):
    """Model for health check responses."""
    status: str
    agent_name: str
    timestamp: int
    uptime_seconds: Optional[int] = None