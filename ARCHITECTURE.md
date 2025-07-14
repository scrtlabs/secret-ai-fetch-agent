# Medical Prediction Agent - Architecture & Sequence Diagrams

## System Overview

This document describes the architecture and interaction patterns of the Medical Prediction Agent system built with the uAgents framework. The system processes medical images through a confidential SecretAI service and returns PDF analysis reports.

## Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        CLI[CLI Client<br/>medical_client.py]
        CLITool[CLI Tool<br/>cli.py]
    end
    
    subgraph "uAgents Framework"
        ClientAgent[Client Agent<br/>Port 8001/8008]
        MedicalAgent[Medical Agent<br/>Port 8000]
        
        subgraph "Protocols"
            MedicalProtocol[Medical Prediction Protocol<br/>Rate Limited: 10/hour]
            HealthProtocol[Health Check Protocol]
        end
        
        subgraph "Models"
            RequestModel[MedicalPredictionRequest]
            ResponseModel[MedicalPredictionResponse]
            HealthModel[Health Request/Response]
            ErrorModel[ErrorMessage]
        end
    end
    
    subgraph "External Services"
        SecretAI[SecretAI Confidential Service<br/>secretai-fetch.scrtlabs.com:23434]
        API[Breast Density Prediction API<br/>/predict/breast-density]
    end
    
    subgraph "Storage & File System"
        TempDir[Temporary Directory<br/>/tmp/medical_agent]
        OutputDir[Output Directory<br/>./reports]
        ImageFiles[Image Files<br/>.jpg, .png]
        PDFReports[PDF Reports]
    end
    
    subgraph "Security & Configuration"
        EnvConfig[Environment Variables<br/>API_TOKEN, ENDPOINTS]
        RateLimit[Rate Limiting<br/>QuotaProtocol]
        Auth[Bearer Token Auth]
    end
    
    %% Client to Agent Communication
    CLI --> ClientAgent
    CLITool --> ClientAgent
    ClientAgent -.->|uAgents Protocol| MedicalAgent
    
    %% Agent Internal Structure
    MedicalAgent --> MedicalProtocol
    MedicalAgent --> HealthProtocol
    MedicalProtocol --> RequestModel
    MedicalProtocol --> ResponseModel
    HealthProtocol --> HealthModel
    
    %% External API Communication
    MedicalAgent -->|HTTPS POST| SecretAI
    SecretAI --> API
    API -->|PDF Response| MedicalAgent
    
    %% File System Operations
    ClientAgent --> ImageFiles
    MedicalAgent --> TempDir
    ClientAgent --> OutputDir
    OutputDir --> PDFReports
    
    %% Security & Configuration
    MedicalAgent --> EnvConfig
    MedicalProtocol --> RateLimit
    MedicalAgent --> Auth
    
    %% Error Handling
    MedicalAgent -.->|Error Cases| ErrorModel
    ClientAgent -.->|Error Cases| ErrorModel
    
    classDef clientClass fill:#e1f5fe
    classDef agentClass fill:#f3e5f5
    classDef externalClass fill:#fff3e0
    classDef storageClass fill:#e8f5e8
    classDef securityClass fill:#fce4ec
    
    class CLI,CLITool,ClientAgent clientClass
    class MedicalAgent,MedicalProtocol,HealthProtocol agentClass
    class SecretAI,API externalClass
    class TempDir,OutputDir,ImageFiles,PDFReports storageClass
    class EnvConfig,RateLimit,Auth securityClass
```

## Component Architecture

```mermaid
graph LR
    subgraph "Medical Agent Components"
        AgentCore[Agent Core<br/>uAgents Framework]
        
        subgraph "Request Handlers"
            PredHandler[Prediction Handler<br/>@medical_protocol.on_message]
            HealthHandler[Health Handler<br/>@health_protocol.on_message]
        end
        
        subgraph "Business Logic"
            ImageProcessor[Image Processor<br/>Base64 Encoding/Decoding]
            APIClient[API Client<br/>aiohttp Sessions]
            FileManager[File Manager<br/>Temp File Cleanup]
            ErrorHandler[Error Handler<br/>Custom Exceptions]
        end
        
        subgraph "External Integrations"
            SecretAPI[SecretAI API Client<br/>Multipart Form Upload]
            TempStorage[Temporary Storage<br/>File System Operations]
        end
    end
    
    AgentCore --> PredHandler
    AgentCore --> HealthHandler
    
    PredHandler --> ImageProcessor
    PredHandler --> APIClient
    PredHandler --> FileManager
    
    APIClient --> SecretAPI
    ImageProcessor --> TempStorage
    FileManager --> TempStorage
    
    PredHandler --> ErrorHandler
    HealthHandler --> ErrorHandler
    
    classDef coreClass fill:#e3f2fd
    classDef handlerClass fill:#f1f8e9
    classDef logicClass fill:#fff8e1
    classDef integrationClass fill:#fce4ec
    
    class AgentCore coreClass
    class PredHandler,HealthHandler handlerClass
    class ImageProcessor,APIClient,FileManager,ErrorHandler logicClass
    class SecretAPI,TempStorage integrationClass
```

## Medical Prediction Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as Medical Client
    participant Agent as Medical Agent
    participant Protocol as Medical Protocol
    participant API as SecretAI API
    participant FS as File System
    participant Logger as Logging System
    
    Note over Client,Logger: Medical Prediction Flow
    
    Client->>Agent: MedicalPredictionRequest
    Note right of Client: Contains:<br/>- Base64 image data<br/>- filename<br/>- patient_id<br/>- metadata
    
    Agent->>Protocol: Route to Medical Protocol
    Protocol->>Protocol: Check Rate Limits
    
    alt Rate limit exceeded
        Protocol->>Agent: Rate limit error
        Agent->>Client: ErrorMessage
    else Rate limit OK
        Protocol->>Logger: Log request details
        
        Protocol->>Protocol: Validate image data
        alt Invalid image data
            Protocol->>Agent: Validation error
            Agent->>Client: ErrorMessage
        else Valid image data
            Protocol->>FS: Create temp file
            Note right of FS: /tmp/medical_agent/temp_uuid_filename
            
            Protocol->>Protocol: Decode base64 image
            Protocol->>FS: Write image bytes
            
            Protocol->>API: HTTP POST with multipart form
            Note right of API: Authorization: Bearer token<br/>Content-Type: multipart/form-data
            
            API->>API: Process medical image
            Note right of API: Breast density analysis<br/>AI/ML prediction
            
            alt API Success
                API->>Protocol: PDF report (binary)
                Protocol->>FS: Clean up temp file
                Protocol->>Protocol: Encode PDF to base64
                
                Protocol->>Logger: Log success
                Protocol->>Agent: MedicalPredictionResponse
                Note right of Protocol: Contains:<br/>- Base64 PDF data<br/>- prediction_id<br/>- status: "success"<br/>- metadata
                Agent->>Client: MedicalPredictionResponse
                
            else API Error
                API->>Protocol: HTTP Error Response
                Protocol->>FS: Clean up temp file
                Protocol->>Logger: Log API error
                Protocol->>Agent: API error
                Agent->>Client: ErrorMessage
            end
        end
    end
```

## Health Check Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as Client Agent
    participant Agent as Medical Agent
    participant Health as Health Protocol
    participant System as System Health
    participant Logger as Logging System
    
    Note over Client,Logger: Health Check Flow
    
    Client->>Agent: HealthRequest
    Agent->>Health: Route to Health Protocol
    
    Health->>Logger: Log health check request
    Health->>System: Check temp directory writable
    
    alt Directory not writable
        System->>Health: Write test failed
        Health->>Health: Set status = "unhealthy"
    else Directory writable
        System->>Health: Write test passed
        Health->>System: Check API configuration
        
        alt Missing API config
            System->>Health: Config validation failed
            Health->>Health: Set status = "unhealthy"
        else Config OK
            System->>Health: All checks passed
            Health->>Health: Set status = "healthy"
        end
    end
    
    Health->>Health: Calculate uptime
    Health->>Logger: Log health status
    
    Health->>Agent: HealthResponse
    Note right of Health: Contains:<br/>- status<br/>- agent_name<br/>- timestamp<br/>- uptime_seconds
    
    Agent->>Client: HealthResponse
```

## CLI Client Interaction Diagram

```mermaid
sequenceDiagram
    participant User as User
    participant CLI as CLI Tool
    participant Client as Client Agent
    participant Medical as Medical Agent
    participant FS as File System
    
    Note over User,FS: CLI Client Interaction Flow
    
    User->>CLI: python cli.py image.jpg --agent-address agent1qxxx
    CLI->>CLI: Parse arguments
    CLI->>CLI: Validate image file exists
    
    alt File not found
        CLI->>User: Error: Image file not found
    else File exists
        CLI->>Client: Create temporary client agent
        Client->>Client: Encode image to base64
        
        Client->>Medical: MedicalPredictionRequest
        
        alt Success Response
            Medical->>Client: MedicalPredictionResponse
            Client->>FS: Save PDF report
            Note right of FS: filename_report_id_timestamp.pdf
            Client->>CLI: Success + output path
            CLI->>User: ✅ Success! Report saved to: ./reports/file.pdf
            
        else Error Response
            Medical->>Client: ErrorMessage
            Client->>CLI: Error details
            CLI->>User: ❌ Error: [error message]
        end
        
        Client->>Client: Cleanup and shutdown
    end
```

## Error Handling Flow

```mermaid
flowchart TD
    Start([Request Received]) --> Validate{Validate Input}
    
    Validate -->|Invalid| ValidationError[ValidationError]
    Validate -->|Valid| RateCheck{Check Rate Limit}
    
    RateCheck -->|Exceeded| RateLimitError[Rate Limit Error]
    RateCheck -->|OK| ProcessImage[Process Image]
    
    ProcessImage --> DecodeB64{Decode Base64}
    DecodeB64 -->|Fail| FileError[FileProcessingError]
    DecodeB64 -->|Success| CreateTemp[Create Temp File]
    
    CreateTemp --> CallAPI[Call SecretAI API]
    CallAPI --> APIResponse{API Response}
    
    APIResponse -->|Timeout| TimeoutError[APIError: Timeout]
    APIResponse -->|Network Error| NetworkError[APIError: Network]
    APIResponse -->|HTTP Error| HTTPError[APIError: HTTP Status]
    APIResponse -->|Success| ProcessResponse[Process PDF Response]
    
    ProcessResponse --> EncodeResponse[Encode to Base64]
    EncodeResponse --> Cleanup[Cleanup Temp Files]
    Cleanup --> Success([Success Response])
    
    ValidationError --> ErrorResponse[Send ErrorMessage]
    RateLimitError --> ErrorResponse
    FileError --> ErrorResponse
    TimeoutError --> ErrorResponse
    NetworkError --> ErrorResponse
    HTTPError --> ErrorResponse
    
    ErrorResponse --> End([End])
    Success --> End
    
    classDef errorClass fill:#ffebee
    classDef successClass fill:#e8f5e8
    classDef processClass fill:#e3f2fd
    
    class ValidationError,RateLimitError,FileError,TimeoutError,NetworkError,HTTPError,ErrorResponse errorClass
    class Success successClass
    class Start,Validate,RateCheck,ProcessImage,DecodeB64,CreateTemp,CallAPI,APIResponse,ProcessResponse,EncodeResponse,Cleanup,End processClass
```

## Data Flow Architecture

```mermaid
flowchart LR
    subgraph "Input Layer"
        ImageFile[Medical Image<br/>.jpg, .png]
        PatientID[Patient ID<br/>Optional]
        Metadata[Request Metadata]
    end
    
    subgraph "Processing Layer"
        B64Encode[Base64 Encoding]
        Validation[Input Validation]
        TempFile[Temporary File<br/>Creation]
    end
    
    subgraph "Transport Layer"
        UAgents[uAgents Protocol<br/>Message Passing]
        HTTP[HTTPS REST API<br/>Multipart Form]
    end
    
    subgraph "External Processing"
        SecretAI[SecretAI Service<br/>Confidential Computing]
        MLModel[ML Model<br/>Breast Density Analysis]
    end
    
    subgraph "Output Layer"
        PDFReport[PDF Medical Report]
        B64Decode[Base64 Decoding]
        FileOutput[File System Output<br/>./reports/]
    end
    
    ImageFile --> B64Encode
    PatientID --> Validation
    Metadata --> Validation
    
    B64Encode --> Validation
    Validation --> TempFile
    TempFile --> UAgents
    
    UAgents --> HTTP
    HTTP --> SecretAI
    SecretAI --> MLModel
    
    MLModel --> PDFReport
    PDFReport --> B64Decode
    B64Decode --> FileOutput
    
    classDef inputClass fill:#e1f5fe
    classDef processClass fill:#f3e5f5
    classDef transportClass fill:#fff3e0
    classDef externalClass fill:#ffebee
    classDef outputClass fill:#e8f5e8
    
    class ImageFile,PatientID,Metadata inputClass
    class B64Encode,Validation,TempFile processClass
    class UAgents,HTTP transportClass
    class SecretAI,MLModel externalClass
    class PDFReport,B64Decode,FileOutput outputClass
```

## Security Architecture

```mermaid
graph TB
    subgraph "Security Layers"
        subgraph "Authentication"
            BearerToken[Bearer Token<br/>API_TOKEN env var]
            TokenValidation[Token Validation<br/>SecretAI Service]
        end
        
        subgraph "Transport Security"
            HTTPS[HTTPS/TLS 1.3<br/>Encrypted Transport]
            CertValidation[Certificate Validation]
        end
        
        subgraph "Input Validation"
            FileValidation[File Type Validation<br/>.jpg, .png only]
            SizeValidation[File Size Limits<br/>Configurable]
            B64Validation[Base64 Validation<br/>Decode verification]
        end
        
        subgraph "Rate Limiting"
            QuotaProtocol[Quota Protocol<br/>10 requests/hour]
            WindowManagement[Time Window Management]
        end
        
        subgraph "Data Protection"
            TempCleanup[Temporary File Cleanup<br/>Automatic deletion]
            MemoryManagement[Secure Memory Handling<br/>No data persistence]
            ErrorSanitization[Error Message Sanitization<br/>No sensitive data leakage]
        end
        
        subgraph "Confidential Computing"
            SecretNetwork[Secret Network<br/>Privacy-preserving]
            EncryptedExecution[Encrypted Execution<br/>TEE/SGX]
        end
    end
    
    BearerToken --> TokenValidation
    HTTPS --> CertValidation
    FileValidation --> SizeValidation
    SizeValidation --> B64Validation
    QuotaProtocol --> WindowManagement
    TempCleanup --> MemoryManagement
    MemoryManagement --> ErrorSanitization
    TokenValidation --> SecretNetwork
    SecretNetwork --> EncryptedExecution
    
    classDef authClass fill:#e8eaf6
    classDef transportClass fill:#e0f2f1
    classDef validationClass fill:#fff3e0
    classDef rateLimitClass fill:#fce4ec
    classDef dataClass fill:#f3e5f5
    classDef confidentialClass fill:#ffebee
    
    class BearerToken,TokenValidation authClass
    class HTTPS,CertValidation transportClass
    class FileValidation,SizeValidation,B64Validation validationClass
    class QuotaProtocol,WindowManagement rateLimitClass
    class TempCleanup,MemoryManagement,ErrorSanitization dataClass
    class SecretNetwork,EncryptedExecution confidentialClass
```

## Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        DevAgent[Medical Agent<br/>Port 8000]
        DevClient[Client<br/>Port 8001]
        LocalFS[Local File System<br/>/tmp/medical_agent]
    end
    
    subgraph "Production Environment"
        subgraph "Container Platform"
            ProdAgent[Medical Agent<br/>Docker Container]
            LoadBalancer[Load Balancer<br/>Multiple Instances]
            PersistentVolume[Persistent Volume<br/>Temp Storage]
        end
        
        subgraph "Monitoring"
            HealthChecks[Health Check Endpoints]
            Logging[Centralized Logging<br/>ELK Stack]
            Metrics[Metrics Collection<br/>Prometheus]
        end
    end
    
    subgraph "External Infrastructure"
        SecretAI[SecretAI Platform<br/>secretai-fetch.scrtlabs.com]
        CDN[Content Delivery Network<br/>Report Distribution]
    end
    
    DevAgent -.->|Development| SecretAI
    ProdAgent -->|Production| SecretAI
    LoadBalancer --> ProdAgent
    ProdAgent --> PersistentVolume
    
    HealthChecks --> ProdAgent
    ProdAgent --> Logging
    ProdAgent --> Metrics
    
    ProdAgent --> CDN
    
    classDef devClass fill:#e1f5fe
    classDef prodClass fill:#e8f5e8
    classDef monitorClass fill:#fff3e0
    classDef externalClass fill:#ffebee
    
    class DevAgent,DevClient,LocalFS devClass
    class ProdAgent,LoadBalancer,PersistentVolume prodClass
    class HealthChecks,Logging,Metrics monitorClass
    class SecretAI,CDN externalClass
```

## Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Framework** | uAgents 0.22.5 | Agent-based communication framework |
| **Runtime** | Python 3.13+ | Application runtime environment |
| **HTTP Client** | aiohttp 3.12.14 | Async HTTP client for API calls |
| **File I/O** | aiofiles 24.1.0 | Async file operations |
| **Data Models** | Pydantic 2.11.7 | Request/response validation |
| **Encoding** | base64 (stdlib) | Image and PDF data encoding |
| **Security** | Bearer Token Auth | API authentication |
| **Rate Limiting** | QuotaProtocol | Built-in rate limiting |
| **Logging** | Python logging | Structured logging |
| **External API** | SecretAI Platform | Confidential ML inference |

## Key Features

- **Event-Driven Architecture**: Built on uAgents framework for scalable agent communication
- **Confidential Computing**: Integration with SecretAI for privacy-preserving medical analysis
- **Rate Limiting**: Built-in quota management to prevent API abuse
- **Comprehensive Error Handling**: Custom exception types for different error scenarios
- **Async Operations**: Full async/await support for non-blocking I/O
- **Security**: Bearer token authentication and input validation
- **File Management**: Automatic cleanup of temporary files
- **Health Monitoring**: Built-in health check endpoints
- **CLI Interface**: Command-line tools for easy integration
- **Flexible Deployment**: Support for both development and production environments