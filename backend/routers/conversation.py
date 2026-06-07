from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.ai_service import chat
from services.speech_service import text_to_speech, transcribe_audio, get_available_voices
import base64

router = APIRouter()

class ChatMessage(BaseModel):
    role: str
    content: str

class ConversationRequest(BaseModel):
    messages: list[ChatMessage]
    mode: str = "FREE CHAT"
    voice: str = "jenny"
    tts_enabled: bool = True

class TranscribeRequest(BaseModel):
    audio_base64: str

@router.post("/chat")
async def conversation_chat(req: ConversationRequest):
    try:
        messages = [{"role": m.role, "content": m.content} for m in req.messages]
        response_text = await chat(messages, req.mode)
        
        audio_base64 = None
        if req.tts_enabled:
            # Only speak the main response, not the correction block
            speech_text = response_text.split("---")[0].strip()
            if speech_text:
                audio_base64 = await text_to_speech(speech_text, req.voice)
        
        return {
            "text": response_text,
            "audio": audio_base64
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/transcribe")
async def transcribe(req: TranscribeRequest):
    try:
        audio_bytes = base64.b64decode(req.audio_base64)
        result = await transcribe_audio(audio_bytes)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/voices")
async def voices():
    return await get_available_voices()

@router.get("/scenarios")
async def scenarios():
    return {
        "scenarios": [
            {"id": "job_interview", "label": "Job Interview", "icon": "💼", "prompt": "You are an interviewer at a tech company. Interview me for a Junior DevOps position. Be professional but friendly."},
            {"id": "restaurant", "label": "At a Restaurant", "icon": "🍽️", "prompt": "You are a waiter at a busy restaurant in New York. I'm a customer ordering food."},
            {"id": "travel", "label": "Traveling Abroad", "icon": "✈️", "prompt": "I just arrived at London Heathrow airport and I'm asking you (airport staff) for help with directions and transport."},
            {"id": "tech_support", "label": "Tech Support", "icon": "💻", "prompt": "I'm calling tech support about a problem with my internet connection. You're the support agent."},
            {"id": "small_talk", "label": "Small Talk", "icon": "☕", "prompt": "We're coworkers having coffee in the break room. Make small talk naturally — ask about my weekend, share something about yours."},
            {"id": "debate", "label": "Debate: AI & Jobs", "icon": "🤖", "prompt": "Let's debate whether AI will take most jobs in the next 10 years. I'll take one side, you take the other. Be direct and challenge my arguments."},
            {"id": "storytelling", "label": "Tell a Story", "icon": "📖", "prompt": "Let's build a short story together. You say one sentence, I say the next. Start the story in an interesting setting."},
            {"id": "free", "label": "Free Chat", "icon": "💬", "prompt": "FREE CHAT — talk about anything I want to talk about. Be a natural conversation partner."},
        ]
    }
