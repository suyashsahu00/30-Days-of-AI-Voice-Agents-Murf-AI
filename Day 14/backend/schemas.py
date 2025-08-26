from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ChatMessage(BaseModel):
    role: str           # 'user' or 'assistant'
    content: str
    timestamp: Optional[datetime] = None

class ChatResponse(BaseModel):
    session_id: str
    user_message: Optional[str]
    assistant_response: str
    audio_base64: Optional[str]
    chat_history_length: int
