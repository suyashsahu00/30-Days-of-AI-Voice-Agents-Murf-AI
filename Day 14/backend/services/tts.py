import os
import httpx

MURF_API_KEY = os.getenv("MURF_API_KEY")

async def text_to_speech(text):
    try:
        url = "https://api.murf.ai/v1/speech/generate"
        payload = {
            "voiceId": "en-US-ken",
            "style": "Conversational",
            "text": text,
            "rate": 0, "pitch": 0,
            "sampleRate": 48000, "format": "MP3", "channelType": "STEREO",
            "pronunciationDictionary": {}, "encodeAsBase64": True
        }
        headers = {"Accept": "application/json", "Content-Type": "application/json", "api-key": MURF_API_KEY}
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            return response.json().get("audioContent")
        return None
    except Exception:
        return None
