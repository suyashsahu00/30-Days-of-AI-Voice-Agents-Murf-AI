import os
import time
import shutil
import requests
from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import assemblyai as aai
from murf import Murf

# Load env variables
load_dotenv()

MURF_API_KEY = os.getenv("MURF_API_KEY")
ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
MURF_API_URL = "https://api.murf.ai/v1/speech/generate"

if not MURF_API_KEY:
    raise Exception("MURF_API_KEY missing in .env")
if not ASSEMBLYAI_API_KEY:
    raise Exception("ASSEMBLYAI_API_KEY missing in .env")

# FastAPI App
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Init SDKs
aai.settings.api_key = ASSEMBLYAI_API_KEY
transcriber = aai.Transcriber()
murf_client = Murf(api_key=MURF_API_KEY)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 1. Murf Text-to-Speech (Day 3/4)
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
    print('Murf TTS:', resp.status_code, resp.text)
    if not resp.ok:
        return JSONResponse(status_code=resp.status_code, content=resp.json())
    resp_json = resp.json()
    audio_url = resp_json.get("audioFile") or resp_json.get("audio_url")
    if not audio_url:
        raise HTTPException(status_code=500, detail="Audio URL not found in Murf response.")
    return {"audioUrl": audio_url}

# 2. Audio Upload Only (Day 5)
@app.post("/upload-audio/")
async def upload_audio(file: UploadFile = File(...)):
    try:
        filename = f"{int(time.time())}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        size = os.path.getsize(file_path)
        return {"filename": filename, "content_type": file.content_type, "size": size}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload: {e}")

# 3. Transcription of Audio (Day 6)
@app.post("/transcribe/file")
async def transcribe_audio(file: UploadFile = File(...)):
    try:
        audio_data = await file.read()
        transcript = transcriber.transcribe(audio_data)
        return {"transcription": transcript.text}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# 4. Echo Bot v2 (Day 7) - Audio -> Transcript -> Murf TTS -> new audio
@app.post("/tts/echo")
async def tts_echo(file: UploadFile = File(...)):
    try:
        # Step 1: Transcribe using AssemblyAI
        audio_data = await file.read()
        transcript = transcriber.transcribe(audio_data)
        transcript_text = transcript.text
        if not transcript_text:
            raise HTTPException(status_code=500, detail="Failed to transcribe the audio.")

        # Step 2: TTS using Murf (can set any available voice_id)
        tts_payload = {
            "voice_id": "en-US-natalie",
            "text": transcript_text,
            "format": "MP3",
            "sample_rate": 16000,
        }
        headers = {
            "api-key": MURF_API_KEY,
            "Content-Type": "application/json",
        }
        response = requests.post(MURF_API_URL, headers=headers, json=tts_payload)
        print('Echo Murf:', response.status_code, response.text)
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)
        resp_json = response.json()
        audio_url = resp_json.get("audioFile") or resp_json.get("audio_url")
        if not audio_url:
            raise HTTPException(status_code=500, detail="Audio URL not found in Murf response")
        return {"audioUrl": audio_url}

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
