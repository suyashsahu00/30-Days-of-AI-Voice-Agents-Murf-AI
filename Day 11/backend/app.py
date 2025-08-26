import asyncio
import os
from fastapi import FastAPI, HTTPException, UploadFile, File, Path
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
import httpx
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="AI Voice Agent with Error Handling", version="1.0.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"]
)

chat_histories = {}

MURF_API_KEY = os.getenv("MURF_API_KEY")
ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class TextRequest(BaseModel):
    text: str

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime = None

FALLBACK_ERROR_MESSAGE = "I'm having trouble connecting right now. Please try again later."


# --- Error-protected utility functions ---

async def safe_tts(text):
    try:
        if not MURF_API_KEY:
            raise Exception("Murf API key missing")
        url = "https://api.murf.ai/v1/speech/generate"
        payload = {
            "voiceId": "en-US-ken",
            "style": "Conversational",
            "text": text,
            "rate": 0,
            "pitch": 0,
            "sampleRate": 48000,
            "format": "MP3",
            "channelType": "STEREO",
            "pronunciationDictionary": {},
            "encodeAsBase64": True
        }
        headers = {"Accept": "application/json", "Content-Type": "application/json", "api-key": MURF_API_KEY}
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            return response.json().get("audioContent")
        raise Exception(response.text)
    except Exception as e:
        print("TTS Error:", e)
        # Local fallback: short beep wav or silence could be generated, here return None to signal fallback.
        return None

async def safe_stt(audio):
    try:
        if not ASSEMBLYAI_API_KEY:
            raise Exception("AssemblyAI API key missing")
        headers = {"authorization": ASSEMBLYAI_API_KEY}
        data = await audio.read()
        async with httpx.AsyncClient() as client:
            upload_response = await client.post(
                "https://api.assemblyai.com/v2/upload", headers=headers, content=data
            )
        if upload_response.status_code != 200:
            raise Exception(f"Failed to upload audio: {upload_response.text}")
        audio_url = upload_response.json()["upload_url"]
        transcript_request = {"audio_url": audio_url}
        async with httpx.AsyncClient() as client:
            transcript_response = await client.post(
                "https://api.assemblyai.com/v2/transcript", headers=headers, json=transcript_request
            )
        if transcript_response.status_code != 200:
            raise Exception(f"Transcription request failed: {transcript_response.text}")
        transcript_id = transcript_response.json()["id"]
        polling_url = f"https://api.assemblyai.com/v2/transcript/{transcript_id}"
        for _ in range(50):
            await asyncio.sleep(2)
            async with httpx.AsyncClient() as client:
                polling_response = await client.get(polling_url, headers=headers)
            if polling_response.status_code != 200:
                continue
            result = polling_response.json()
            if result["status"] == "completed":
                return result["text"]
            elif result["status"] == "error":
                raise Exception(result.get("error", "Unknown error"))
        raise Exception("Transcription timed out")
    except Exception as e:
        print("STT Error:", e)
        return None

async def safe_llm(messages_history):
    try:
        if not GEMINI_API_KEY:
            raise Exception("Gemini API key missing")
        conversation_text = ""
        for msg in messages_history:
            role = "User" if msg["role"] == "user" else "Assistant"
            conversation_text += f"{role}: {msg['content']}\n"
        prompt = f"""You are Sydney, a helpful AI assistant. Here's our conversation history:

{conversation_text}

Please respond naturally to the most recent user message, keeping the conversation context in mind. Be concise but helpful."""
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        headers = {"Content-Type": "application/json"}
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            result = response.json()
            return result["candidates"][0]["content"]["parts"][0]["text"]
        raise Exception(response.text)
    except Exception as e:
        print("LLM Error:", e)
        return None

@app.post("/agent/chat/{session_id}")
async def chat_with_history(session_id: str = Path(...), audio: UploadFile = File(...)):
    try:
        user_message = await safe_stt(audio)
        if not user_message:
            assistant_response = FALLBACK_ERROR_MESSAGE
            audio_base64 = await safe_tts(assistant_response)
            return {
                "session_id": session_id,
                "user_message": None,
                "assistant_response": assistant_response,
                "audio_base64": audio_base64,
                "chat_history_length": len(chat_histories.get(session_id, []))
            }

        if session_id not in chat_histories:
            chat_histories[session_id] = []

        chat_histories[session_id].append(ChatMessage(role="user", content=user_message, timestamp=datetime.now()).dict())
        llm_response = await safe_llm(chat_histories[session_id])
        if not llm_response:
            llm_response = FALLBACK_ERROR_MESSAGE

        chat_histories[session_id].append(ChatMessage(role="assistant", content=llm_response, timestamp=datetime.now()).dict())
        audio_base64 = await safe_tts(llm_response)
        # Still provide fallback if TTS fails
        if not audio_base64:
            fallback_tts = await safe_tts(FALLBACK_ERROR_MESSAGE)
            return {
                "session_id": session_id,
                "user_message": user_message,
                "assistant_response": FALLBACK_ERROR_MESSAGE,
                "audio_base64": fallback_tts,
                "chat_history_length": len(chat_histories[session_id])
            }

        return {
            "session_id": session_id,
            "user_message": user_message,
            "assistant_response": llm_response,
            "audio_base64": audio_base64,
            "chat_history_length": len(chat_histories[session_id])
        }
    except Exception as e:
        print("Server Chat Handler Error:", e)
        fallback_tts = await safe_tts(FALLBACK_ERROR_MESSAGE)
        return {
            "session_id": session_id,
            "user_message": None,
            "assistant_response": FALLBACK_ERROR_MESSAGE,
            "audio_base64": fallback_tts,
            "chat_history_length": len(chat_histories.get(session_id, []))
        }

@app.get("/agent/chat/{session_id}/history")
async def get_chat_history(session_id: str = Path(...)):
    return {
        "session_id": session_id,
        "history": chat_histories.get(session_id, [])
    }
