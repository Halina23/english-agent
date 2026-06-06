from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.speech_service import text_to_speech

router = APIRouter()

class TTSRequest(BaseModel):
    text: str
    voice: str = "jenny"

@router.post("/tts")
async def tts(req: TTSRequest):
    try:
        audio_b64 = await text_to_speech(req.text, req.voice)
        return {"audio": audio_b64}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
