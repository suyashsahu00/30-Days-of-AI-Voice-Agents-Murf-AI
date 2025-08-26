import os
import time
import shutil
import requests
from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import assemblyai as aai

# Load env variables
load_dotenv()

MURF_API_KEY = os.getenv("MURF_API_KEY")
ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")

if not MURF_API_KEY:
    raise Exception("MURF_API_KEY missing in .env")
if not ASSEMBLYAI_API_KEY:
    raise Exception("ASSEMBLYAI_API_KEY missing in .env")

MURF_API_URL = "https://api.murf.ai/v1/speech/generate"

# Init FastAPI
app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AssemblyAI
aai.settings.api_key = ASSEMBLYAI_API_KEY
transcriber = aai.Transcriber()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ----------- Murf API (Text-to-Speech) -----------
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

    if not resp.ok:
        return JSONResponse(status_code=resp.status_code, content=resp.json())

    resp_json = resp.json()
    audio_url = resp_json.get("audioFile") or resp_json.get("audio_url", "")
    if not audio_url:
        raise HTTPException(status_code=500, detail="Audio URL not found in Murf response.")

    return {"audioUrl": audio_url}

# ----------- File Upload (from Day 5) -----------
@app.post("/upload-audio/")
async def upload_audio(file: UploadFile = File(...)):
    try:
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

# ----------- AssemblyAI Transcription (Day 6) -----------
@app.post("/transcribe/file")
async def transcribe_audio(file: UploadFile = File(...)):
    try:
        audio_data = await file.read()
        transcript = transcriber.transcribe(audio_data)
        return {"transcription": transcript.text}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
