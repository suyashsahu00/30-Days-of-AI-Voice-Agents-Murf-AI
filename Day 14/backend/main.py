import os
from fastapi import FastAPI, UploadFile, File, Path
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from services.stt import stt_transcribe
from services.llm import get_llm_response
from services.tts import text_to_speech
from schemas import ChatMessage, ChatResponse

import dotenv
dotenv.load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"]
)
chat_histories = {}

FALLBACK_ERROR_MESSAGE = "I'm having trouble connecting right now. Please try again later."

@app.post("/agent/chat/{session_id}")
async def chat_with_history(session_id: str = Path(...), audio: UploadFile = File(...)):
    try:
        user_message = await stt_transcribe(audio)
        if not user_message:
            assistant_response = FALLBACK_ERROR_MESSAGE
            audio_base64 = None
            return ChatResponse(
                session_id=session_id,
                user_message=None,
                assistant_response=assistant_response,
                audio_base64=audio_base64,
                chat_history_length=len(chat_histories.get(session_id, []))
            )

        if session_id not in chat_histories:
            chat_histories[session_id] = []

        chat_histories[session_id].append(ChatMessage(
            role="user", content=user_message, timestamp=datetime.now()
        ).dict())
        llm_response = await get_llm_response(chat_histories[session_id])
        if not llm_response:
            llm_response = FALLBACK_ERROR_MESSAGE

        chat_histories[session_id].append(ChatMessage(
            role="assistant", content=llm_response, timestamp=datetime.now()
        ).dict())
        audio_base64 = await text_to_speech(llm_response)
        # If TTS fails, just send the response text with no audio.
        return ChatResponse(
            session_id=session_id,
            user_message=user_message,
            assistant_response=llm_response,
            audio_base64=audio_base64,
            chat_history_length=len(chat_histories[session_id])
        )
    except Exception as e:
        return ChatResponse(
            session_id=session_id,
            user_message=None,
            assistant_response=FALLBACK_ERROR_MESSAGE,
            audio_base64=None,
            chat_history_length=len(chat_histories.get(session_id, []))
        )

@app.get("/agent/chat/{session_id}/history")
async def get_chat_history(session_id: str = Path(...)):
    return {
        "session_id": session_id,
        "history": chat_histories.get(session_id, [])
    }
