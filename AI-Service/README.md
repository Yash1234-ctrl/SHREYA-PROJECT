# AI-Service

AI-Service is a FastAPI-based application for crop recommendation, fertilizer quantity prediction, and soil health analysis. It serves a frontend from the static folder and exposes REST API endpoints for machine learning inference.

## Project Overview

This service includes:
- Crop prediction using trained ML models
- Fertilizer quantity prediction
- Soil health score calculation
- Authentication endpoints for user access
- A simple frontend UI served from the static folder

## Prerequisites

Before starting the service, make sure you have:
- Python 3.10+ installed
- A virtual environment created for the project
- Internet access for installing Python packages

## Setup Instructions

### 1. Open the project folder
```bash
cd D:\Shreya Project\AI-Service
```

### 2. Create and activate a virtual environment
On Windows PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

If you want to install dependencies using the virtual environment explicitly:
```powershell
D:\Shreya Project\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Run the service
You can start the app in either of these ways:

#### Option A: Run directly with Python
```bash
python app.py
```

#### Option B: Run with Uvicorn
```bash
uvicorn app:app --reload
```

The app will start on:
- http://127.0.0.1:8000

## API Documentation

Once the server is running, you can view the Swagger UI at:
- http://127.0.0.1:8000/docs

## Available Endpoints

### Authentication
- POST /api/auth/register
- POST /api/auth/login

### Prediction
- POST /api/predict-crop
- POST /api/predict-fertilizer
- POST /api/calculate-soil-health

### Frontend
- GET /

## Request Example

### Predict crop
```bash
curl -X POST "http://127.0.0.1:8000/api/predict-crop" \
  -H "Content-Type: application/json" \
  -d '{
    "N": 80,
    "P": 40,
    "K": 20,
    "temperature": 25,
    "humidity": 70,
    "ph": 6.5,
    "rainfall": 100
  }'
```

## Troubleshooting

### Module not found error
If you see errors like `ModuleNotFoundError`, install the requirements again:
```bash
pip install -r requirements.txt
```

### Port already in use
If port 8000 is already occupied, stop the old process or change the port:
```bash
uvicorn app:app --reload --port 8001
```

### Environment variables
The application loads settings from a `.env` file if present. Make sure the file exists in the AI-Service folder if you need custom configuration.

## Folder Structure

- app.py - Main FastAPI application
- auth.py - Authentication routes
- predict_crop.py - Crop prediction logic
- predict_fertilizer.py - Fertilizer prediction logic
- soil_health.py - Soil health scoring logic
- static/ - Frontend HTML, CSS, and JavaScript files
- models/ - Trained model files
- requirements.txt - Python dependencies
