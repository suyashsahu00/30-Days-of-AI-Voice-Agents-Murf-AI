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
import google.generativeai as genai
from pydantic import BaseModel

# Load environment variables
load_dotenv()

MURF_API_KEY = os.getenv("MURF_API_KEY")
ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MURF_API_URL = "https://api.murf.ai/v1/speech/generate"

if not MURF_API_KEY or not ASSEMBLYAI_API_KEY or not GEMINI_API_KEY:
    raise Exception("One or more API keys missing in .env")

# FastAPI app and CORS
app = FastAPI()
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

# Initialize SDKs
aai.settings.api_key = ASSEMBLYAI_API_KEY
transcriber = aai.Transcriber()
murf_client = Murf(api_key=MURF_API_KEY)
genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel("gemini-1.5-flash")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Day 3/4 Murf TTS endpoint (unchanged)
@app.post("/api/generate-audio")
async def generate_audio(request: Request):
    data = await request.json()
    text = data.get("text")
    if not text:
        raise HTTPException(400, "Text is required.")
    payload = {
        "voice_id": "en-US-natalie",
        "text": text[:3000],  # safety limit on length
        "format": "MP3",
        "sample_rate": 16000,
    }
    headers = {"api-key": MURF_API_KEY, "Content-Type": "application/json"}
    resp = requests.post(MURF_API_URL, headers=headers, json=payload)
    if not resp.ok:
        return JSONResponse(status_code=resp.status_code, content=resp.json())
    audio_url = resp.json().get("audioFile") or resp.json().get("audio_url")
    if not audio_url:
        raise HTTPException(500, "Audio URL not found in Murf response.")
    return {"audioUrl": audio_url}

# Day 5 upload endpoint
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
        raise HTTPException(500, f"Failed to upload: {e}")

# Day 6 transcription endpoint
@app.post("/transcribe/file")
async def transcribe_audio(file: UploadFile = File(...)):
    try:
        audio_data = await file.read()
        transcript = transcriber.transcribe(audio_data)
        return {"transcription": transcript.text}
    except Exception as e:
        return JSONResponse(500, {"error": str(e)})

# Day 7 Echo bot v2
@app.post("/tts/echo")
async def tts_echo(file: UploadFile = File(...)):
    try:
        audio_data = await file.read()
        transcript = transcriber.transcribe(audio_data)
        transcript_text = transcript.text
        if not transcript_text:
            raise HTTPException(500, "Failed to transcribe the audio.")
        tts_payload = {
            "voice_id": "en-US-natalie",
            "text": transcript_text[:3000],  # respect char limit here too
            "format": "MP3",
            "sample_rate": 16000,
        }
        headers = {"api-key": MURF_API_KEY, "Content-Type": "application/json"}
        response = requests.post(MURF_API_URL, headers=headers, json=tts_payload)
        if response.status_code != 200:
            raise HTTPException(response.status_code, response.text)
        audio_url = response.json().get("audioFile") or response.json().get("audio_url")
        if not audio_url:
            raise HTTPException(500, "Audio URL not found in Murf response")
        return {"audioUrl": audio_url}
    except Exception as e:
        return JSONResponse(500, {"error": str(e)})

# Day 8 Gemini LLM query endpoint (text input)
class LLMQuery(BaseModel):
    text: str

@app.post("/llm/query")
async def llm_query(query: LLMQuery):
    try:
        result = gemini_model.generate_content(query.text)
        output = getattr(result, "text", None) or (
            result.candidates[0].content.parts[0].text if getattr(result, "candidates", None) else "[No valid response]"
        )
        return {"response": output[:3000]}  # truncate to respect Murf char limit
    except Exception as e:
        return JSONResponse(500, {"error": str(e)})

# Day 9: Full Non-Streaming Pipeline
@app.post("/llm/query/audio")
async def llm_query_audio(file: UploadFile = File(...)):
    try:
        # Step 1: Speech to text using AssemblyAI
        audio_data = await file.read()
        transcript = transcriber.transcribe(audio_data)
        transcript_text = transcript.text
        if not transcript_text:
            raise HTTPException(500, "Failed to transcribe the audio.")

        # Step 2: Text to Gemini LLM
        llm_result = gemini_model.generate_content(transcript_text)
        llm_text = getattr(llm_result, "text", None) or (
            llm_result.candidates[0].content.parts[0].text
            if getattr(llm_result, "candidates", None) else "[No valid response]"
        )

        # Step 3: Limit to 3000 chars for Murf
        murf_text = llm_text[:3000]

        # Step 4: Send LLM text to Murf TTS
        tts_payload = {
            "voice_id": "en-US-natalie",
            "text": murf_text,
            "format": "MP3",
            "sample_rate": 16000,
        }
        headers = {"api-key": MURF_API_KEY, "Content-Type": "application/json"}
        murf_response = requests.post(MURF_API_URL, headers=headers, json=tts_payload)
        if murf_response.status_code != 200:
            raise HTTPException(murf_response.status_code, murf_response.text)
        audio_url = murf_response.json().get("audioFile") or murf_response.json().get("audio_url")
        if not audio_url:
            raise HTTPException(500, "Audio URL not found in Murf response.")

        # ——— Return both AI voice audio AND transcription (LLM reply) ———
        return {"audioUrl": audio_url, "transcription": murf_text}

    except Exception as e:
        return JSONResponse(500, {"error": str(e)})
