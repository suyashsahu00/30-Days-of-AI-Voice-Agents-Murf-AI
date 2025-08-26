from fastapi import FastAPI, HTTPException, UploadFile, File, Path
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import json
import os
from dotenv import load_dotenv
import uuid
from datetime import datetime
import httpx
import asyncio 

load_dotenv()

app = FastAPI(title="AI Voice Agent with Chat History", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory chat history storage - {session_id: [messages]}
chat_histories = {}

# Environment variables
MURF_API_KEY = os.getenv("MURF_API_KEY")
ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class TextRequest(BaseModel):
    text: str

class ChatMessage(BaseModel):
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: datetime = None

@app.get("/")
async def root():
    return {"message": "AI Voice Agent with Chat History - Day 10!"}

@app.post("/tts")
async def text_to_speech(request: TextRequest):
    """Convert text to speech using Murf API"""
    try:
        url = "https://api.murf.ai/v1/speech/generate"
        
        payload = {
            "voiceId": "en-US-ken",
            "style": "Conversational",
            "text": request.text,
            "rate": 0,
            "pitch": 0,
            "sampleRate": 48000,
            "format": "MP3",
            "channelType": "STEREO",
            "pronunciationDictionary": {},
            "encodeAsBase64": True
        }
        
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "api-key": MURF_API_KEY
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers)
            
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=500, detail=f"Murf API error: {response.text}")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS Error: {str(e)}")



@app.post("/stt")
async def speech_to_text(audio: UploadFile = File(...)):
    """Convert speech to text using AssemblyAI, with improved polling"""
    try:
        # Step 1: Upload audio file to AssemblyAI
        headers = {"authorization": ASSEMBLYAI_API_KEY}
        data = await audio.read()
        async with httpx.AsyncClient() as client:
            upload_response = await client.post(
                "https://api.assemblyai.com/v2/upload",
                headers=headers,
                content=data
            )
        if upload_response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Failed to upload audio: {upload_response.text}")
        audio_url = upload_response.json()["upload_url"]

        # Step 2: Request transcription
        transcript_request = {"audio_url": audio_url}
        async with httpx.AsyncClient() as client:
            transcript_response = await client.post(
                "https://api.assemblyai.com/v2/transcript",
                headers=headers,
                json=transcript_request
            )
        if transcript_response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Transcription request failed: {transcript_response.text}")
        transcript_id = transcript_response.json()["id"]

        # Step 3: Poll for result (with delay)
        polling_url = f"https://api.assemblyai.com/v2/transcript/{transcript_id}"
        for _ in range(50):  # Try up to 50 times (about 100 seconds max)
            await asyncio.sleep(2)  # Wait 2 seconds between polls
            async with httpx.AsyncClient() as client:
                polling_response = await client.get(polling_url, headers=headers)
            if polling_response.status_code != 200:
                continue  # Keep polling
            result = polling_response.json()
            if result["status"] == "completed":
                return {"transcript": result["text"]}
            elif result["status"] == "error":
                raise HTTPException(status_code=500, detail=f"Transcription failed: {result.get('error', 'Unknown error')}")
        # If we exit loop, it means timeout
        raise HTTPException(status_code=500, detail="Transcription timed out, please try again.")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"STT Error: {str(e)}")

async def get_gemini_response(messages_history):
    """Get response from Gemini LLM with chat history"""
    try:
        # Format messages for Gemini
        conversation_text = ""
        for msg in messages_history:
            role = "User" if msg["role"] == "user" else "Assistant"
            conversation_text += f"{role}: {msg['content']}\n"
        
        prompt = f"""You are Sydney, a helpful AI assistant. Here's our conversation history:

{conversation_text}

Please respond naturally to the most recent user message, keeping the conversation context in mind. Be concise but helpful."""

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
        
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        }
                    ]
                }
            ]
        }
        
        headers = {
            "Content-Type": "application/json"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers)
            
        if response.status_code == 200:
            result = response.json()
            return result["candidates"][0]["content"]["parts"][0]["text"]
        else:
            raise HTTPException(status_code=500, detail=f"Gemini API error: {response.text}")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM Error: {str(e)}")

@app.post("/agent/chat/{session_id}")
async def chat_with_history(
    session_id: str = Path(..., description="Session ID for chat history"),
    audio: UploadFile = File(...)
):
    """Main endpoint: Audio -> STT -> Chat History -> LLM -> TTS -> Audio"""
    try:
        # Step 1: Convert audio to text (STT)
        stt_result = await speech_to_text(audio)
        user_message = stt_result["transcript"]
        
        # Step 2: Get or create chat history for this session
        if session_id not in chat_histories:
            chat_histories[session_id] = []
        
        # Step 3: Add user message to history
        user_chat_message = ChatMessage(
            role="user",
            content=user_message,
            timestamp=datetime.now()
        )
        chat_histories[session_id].append(user_chat_message.dict())
        
        # Step 4: Get LLM response with chat history context
        llm_response = await get_gemini_response(chat_histories[session_id])
        
        # Step 5: Add assistant response to history
        assistant_chat_message = ChatMessage(
            role="assistant", 
            content=llm_response,
            timestamp=datetime.now()
        )
        chat_histories[session_id].append(assistant_chat_message.dict())
        
        # Step 6: Convert response to speech (TTS)
        tts_request = TextRequest(text=llm_response)
        tts_result = await text_to_speech(tts_request)
        
        return {
            "session_id": session_id,
            "user_message": user_message,
            "assistant_response": llm_response,
            "audio_base64": tts_result.get("audioContent"),
            "chat_history_length": len(chat_histories[session_id])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat Error: {str(e)}")

@app.get("/agent/chat/{session_id}/history")
async def get_chat_history(session_id: str = Path(...)):
    """Get chat history for a session"""
    if session_id not in chat_histories:
        return {"session_id": session_id, "history": []}
    
    return {
        "session_id": session_id,
        "history": chat_histories[session_id]
    }

@app.delete("/agent/chat/{session_id}")
async def clear_chat_history(session_id: str = Path(...)):
    """Clear chat history for a session"""
    if session_id in chat_histories:
        del chat_histories[session_id]
    
    return {"message": f"Chat history cleared for session {session_id}"}

@app.get("/sessions")
async def get_active_sessions():
    """Get all active session IDs"""
    return {
        "active_sessions": list(chat_histories.keys()),
        "total_sessions": len(chat_histories)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
