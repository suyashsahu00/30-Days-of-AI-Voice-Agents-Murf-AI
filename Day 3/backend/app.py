import os
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import requests

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MURF_API_KEY = os.environ.get("MURF_API_KEY")
MURF_API_URL = "https://api.murf.ai/v1/speech/generate"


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
    print(resp.status_code, resp.text)  # Debug

    try:
        resp.raise_for_status()
    except Exception as e:
        return JSONResponse(status_code=resp.status_code, content=resp.json())

    resp_json = resp.json()
    
    audio_url = resp_json.get("audioFile") or resp_json.get("audio_url", "")
    if not audio_url:
        raise HTTPException(status_code=500, detail="audio_url nor audioFile not found.")
    return {"audioUrl": audio_url}
