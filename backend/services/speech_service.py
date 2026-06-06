import whisper
import edge_tts
import asyncio
import tempfile
import os
import base64

# Load whisper model once at startup (use "base" for speed, "small" for accuracy)
_whisper_model = None

def get_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        print("Loading Whisper model (first time may take a moment)...")
        _whisper_model = whisper.load_model("base")
    return _whisper_model

async def transcribe_audio(audio_bytes: bytes) -> dict:
    """Transcribe audio bytes using Whisper."""
    model = get_whisper_model()
    
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
        f.write(audio_bytes)
        tmp_path = f.name
    
    try:
        result = model.transcribe(tmp_path, language="en")
        return {
            "text": result["text"].strip(),
            "language": result.get("language", "en")
        }
    finally:
        os.unlink(tmp_path)

async def text_to_speech(text: str, voice: str = "en-US-JennyNeural") -> str:
    """Convert text to speech using Edge-TTS. Returns base64 audio."""
    
    available_voices = {
        "jenny": "en-US-JennyNeural",      # Female, natural American
        "guy": "en-US-GuyNeural",           # Male, natural American  
        "aria": "en-US-AriaNeural",         # Female, warm
        "ryan": "en-GB-RyanNeural",         # Male, British
        "sonia": "en-GB-SoniaNeural",       # Female, British
    }
    
    selected_voice = available_voices.get(voice, voice)
    
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        tmp_path = f.name
    
    try:
        tts = edge_tts.Communicate(text, selected_voice)
        await tts.save(tmp_path)
        
        with open(tmp_path, "rb") as f:
            audio_data = f.read()
        
        return base64.b64encode(audio_data).decode("utf-8")
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

async def get_available_voices() -> list:
    """Return curated list of good English voices."""
    return [
        {"id": "jenny", "name": "Jenny", "accent": "American", "gender": "Female"},
        {"id": "guy", "name": "Guy", "accent": "American", "gender": "Male"},
        {"id": "aria", "name": "Aria", "accent": "American", "gender": "Female"},
        {"id": "ryan", "name": "Ryan", "accent": "British", "gender": "Male"},
        {"id": "sonia", "name": "Sonia", "accent": "British", "gender": "Female"},
    ]
