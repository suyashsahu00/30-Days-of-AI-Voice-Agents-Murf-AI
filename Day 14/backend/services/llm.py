import os
import httpx

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

async def get_llm_response(messages_history):
    try:
        conversation_text = ""
        for msg in messages_history:
            role = "User" if msg["role"] == "user" else "Assistant"
            conversation_text += f"{role}: {msg['content']}\n"
        prompt = f"""\nYou are Sydney, a helpful AI assistant. Here's our conversation history:\n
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
        return None
    except Exception:
        return None
