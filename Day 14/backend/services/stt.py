import os
import httpx
import asyncio

ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")

async def stt_transcribe(audio):
    try:
        headers = {"authorization": ASSEMBLYAI_API_KEY}
        data = await audio.read()
        async with httpx.AsyncClient() as client:
            upload_response = await client.post(
                "https://api.assemblyai.com/v2/upload", headers=headers, content=data
            )
        if upload_response.status_code != 200:
            return None
        audio_url = upload_response.json()["upload_url"]

        transcript_request = {"audio_url": audio_url}
        async with httpx.AsyncClient() as client:
            transcript_response = await client.post(
                "https://api.assemblyai.com/v2/transcript", headers=headers, json=transcript_request
            )
        if transcript_response.status_code != 200:
            return None
        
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
                return None
        return None
    except Exception:
        return None
