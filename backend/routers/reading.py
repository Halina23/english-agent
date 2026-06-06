from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.ai_service import generate_reading, evaluate_reading

router = APIRouter()

class ReadingAnswers(BaseModel):
    text: str
    questions: list[dict]
    answers: list[str]

@router.get("/generate/{topic}")
async def reading_generate(topic: str):
    try:
        data = await generate_reading(topic)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/evaluate")
async def reading_evaluate(req: ReadingAnswers):
    try:
        result = await evaluate_reading(req.text, req.questions, req.answers)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/topics")
async def reading_topics():
    return {
        "topics": [
            {"id": "daily_life", "label": "Daily Life", "icon": "🏠"},
            {"id": "technology", "label": "Technology", "icon": "💻"},
            {"id": "environment", "label": "Environment", "icon": "🌱"},
            {"id": "health", "label": "Health & Wellness", "icon": "💪"},
            {"id": "travel", "label": "Travel", "icon": "✈️"},
            {"id": "food_culture", "label": "Food & Culture", "icon": "🍜"},
            {"id": "career", "label": "Career & Work", "icon": "💼"},
            {"id": "pop_culture", "label": "Pop Culture", "icon": "🎬"},
        ]
    }
