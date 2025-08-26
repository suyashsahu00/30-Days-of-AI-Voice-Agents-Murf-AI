from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import requests
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

MURF_API_KEY = os.getenv("MURF_API_KEY")
MURF_API_URL = "https://api.murf.ai/v1/speech/generate-with-key"

app = FastAPI(title="Murf TTS API", description="Text-to-Speech API using Murf AI", version="1.0.0")

# Add CORS middleware to allow requests from Day 1 Flask server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5000", "http://localhost:5000"],  # Day 1 Flask server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Input schema for speech synthesis with proper validation
class TextPayload(BaseModel):
    text: str = Field(..., min_length=1, description="Text to convert to speech")

    voice_id: Optional[str] = Field(default="en-US-natalie", description="Voice ID")
    
    class Config:
        json_schema_extra = {  # ✅ CHANGED: schema_extra → json_schema_extra
            "example": {
                "text": "Hello! This is my Day 2 Murf AI challenge!",
                "voice_id": "en-US-natalie"
            }
        }



# Mount static folder for assets (e.g., audio files, CSS, JS)
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
except RuntimeError:
    # Static folder doesn't exist - that's okay for testing
    pass

# Serve frontend HTML at root
@app.get("/")
def read_root():
    return FileResponse("index.html")

# API status endpoint (moved from root)
@app.get("/api/status")
def api_status():
    return {"message": "Murf TTS API is running!", "status": "success", "day": 2}

# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy", 
        "service": "Murf TTS API",
        "api_key_configured": bool(MURF_API_KEY),
        "message": "Day 2 Challenge Server Ready!"
    }

# Text-to-Speech endpoint with complete error handling
@app.post("/synthesize")
def synthesize(payload: TextPayload):
    if not MURF_API_KEY:
        raise HTTPException(
            status_code=500, 
            detail="MURF_API_KEY not configured. Please add it to your .env file."
        )
    
    # Proper headers for Murf API
    headers = {
        "api-key": MURF_API_KEY,
        "Content-Type": "application/json"
    }
    
    # Request data with correct Murf API format
    data = {
        "voiceId": payload.voice_id,
        "style": "Conversational",
        "text": payload.text,
        "rate": 0,
        "pitch": 0,
        "sampleRate": 48000,
        "format": "MP3",
        "channelType": "MONO",
        "pronunciationDictionary": {},
        "encodeAsBase64": False,
        "variation": 1
    }
    
    try:
        # Make request to Murf API
        response = requests.post(MURF_API_URL, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        
        # Return successful response
        return JSONResponse(content={
            "success": True,
            "audio_url": result.get("audio_file"),
            "text": payload.text,
            "voice_id": payload.voice_id,
            "message": "Speech generated successfully!",
            "day_2_status": "COMPLETED"
        })
        
    except requests.exceptions.RequestException as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Murf API request failed: {str(e)}"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=500, 
            detail="Invalid JSON response from Murf API"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Unexpected error: {str(e)}"
        )

# Test endpoint for debugging (optional)
@app.post("/test-synthesize")
def test_synthesize(payload: TextPayload):
    """Test endpoint that doesn't call Murf API - for debugging"""
    return {
        "success": True,
        "message": "Validation successful! Your data format is correct.",
        "received_text": payload.text,
        "received_voice_id": payload.voice_id,
        "note": "This is a test endpoint - no actual TTS generation"
    }


# Get available voices (bonus endpoint)
@app.get("/voices")
def get_voices():
    """Get available voices from Murf (if API supports it)"""
    return {
        "available_voices": [
            "en-US-natalie",
            "en-US-kai", 
            "en-GB-sarah",
            "en-AU-olivia"
        ],
        "note": "Sample voices - check Murf documentation for complete list"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

