import os
from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import requests
import shutil
import time


load_dotenv()
MURF_API_KEY = os.environ.get("MURF_API_KEY")
MURF_API_URL = "https://api.murf.ai/v1/speech/generate"

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)



# --- Uploads directory (for Echo Bot uploads etc) ---
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- Murf API - Text to Speech Endpoint (Day 3/Day 4/Day 7 etc) ---
@app.post("/api/generate-audio")
async def generate_audio(request: Request):
    data = await request.json()
    text = data.get("text")
    if not text:
        raise HTTPException(status_code=400, detail="Text is required.")

    payload = {
        "voice_id": "en-US-natalie",
        "text": text,
        "format": "MP3",
        "sample_rate": 16000
    }
    headers = {
        "api-key": MURF_API_KEY,
        "Content-Type": "application/json"
    }
    resp = requests.post(MURF_API_URL, headers=headers, json=payload)
    print(resp.status_code, resp.text)  # Debugging
    try:
        resp.raise_for_status()
    except Exception as e:
        return JSONResponse(status_code=resp.status_code, content=resp.json())
    resp_json = resp.json()
    # Support both Murf API field names for future safety
    audio_url = resp_json.get("audioFile") or resp_json.get("audio_url", "")
    if not audio_url:
        raise HTTPException(status_code=500, detail="audio_url/audioFile not found.")
    return {"audioUrl": audio_url}

# --- File Upload Endpoint (Day 5, Day 6, etc) ---
@app.post("/upload-audio/")
async def upload_audio(file: UploadFile = File(...)):
    try:
        # Make filename unique by appending timestamp (avoid accidental overwrites)
        filename = f"{int(time.time())}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        size = os.path.getsize(file_path)
        return {
            "filename": filename,
            "content_type": file.content_type,
            "size": size
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload: {e}")
