from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.video_service import search_videos, get_transcript
from services.speech_service import transcribe_audio
from services.ai_service import evaluate_shadowing
import base64

router = APIRouter()

class ShadowingRequest(BaseModel):
    original_text: str
    audio_base64: str

@router.get("/videos/{topic}")
async def get_videos(topic: str, limit: int = 6):
    try:
        videos = await search_videos(topic, limit)
        return {"videos": videos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/transcript/{video_id}")
async def transcript(video_id: str):
    try:
        data = await get_transcript(video_id)
        return {"transcript": data}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/shadow")
async def shadow_evaluate(req: ShadowingRequest):
    try:
        audio_bytes = base64.b64decode(req.audio_base64)
        
        # Transcribe what user said
        transcription = await transcribe_audio(audio_bytes)
        user_said = transcription["text"]
        
        # Evaluate with Claude
        evaluation = await evaluate_shadowing(req.original_text, user_said)
        evaluation["user_transcription"] = user_said
        
        return evaluation
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/topics")
async def topics():
    return {
        "topics": [
            {"id": "news", "label": "News", "icon": "📰"},
            {"id": "tech", "label": "Technology", "icon": "💻"},
            {"id": "science", "label": "Science", "icon": "🔬"},
            {"id": "travel", "label": "Travel", "icon": "✈️"},
            {"id": "business", "label": "Business", "icon": "📊"},
            {"id": "culture", "label": "Culture", "icon": "🌍"},
            {"id": "food", "label": "Food", "icon": "🍕"},
            {"id": "sports", "label": "Sports", "icon": "⚽"},
        ]
    }
