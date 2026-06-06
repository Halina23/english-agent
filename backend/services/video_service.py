from youtube_transcript_api import YouTubeTranscriptApi
from googleapiclient.discovery import build
import os
import re

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")

# Curated channels known for clear English (good for ESL learners)
GOOD_ESL_CHANNELS = {
    "news": ["BBC News", "VOA Learning English", "CBS News"],
    "tech": ["Fireship", "TED", "Kurzgesagt"],
    "lifestyle": ["Pick Up Limes", "Matt D'Avella"],
    "science": ["Veritasium", "SciShow", "Mark Rober"],
    "business": ["TED", "Y Combinator", "How Money Works"],
    "culture": ["TED", "Vox", "Now This"],
}

SEARCH_QUERIES = {
    "news": "short news explained english",
    "tech": "tech explained 2 minutes",
    "science": "science facts explained short",
    "travel": "travel tips english",
    "business": "business english conversation",
    "culture": "culture facts explained",
    "food": "food culture explained english",
    "sports": "sports explained english",
}

def extract_video_id(url: str) -> str:
    """Extract YouTube video ID from various URL formats."""
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return url  # assume it's already an ID

async def search_videos(topic: str, max_results: int = 8) -> list:
    """Search YouTube for ESL-friendly videos on a topic."""
    if not YOUTUBE_API_KEY:
        # Return mock data if no API key configured
        return get_mock_videos(topic)
    
    try:
        youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)
        query = SEARCH_QUERIES.get(topic, f"{topic} explained english")
        
        request = youtube.search().list(
            part="snippet",
            q=query,
            type="video",
            videoDuration="short",  # under 4 minutes
            videoCaption="closedCaption",  # must have captions
            relevanceLanguage="en",
            maxResults=max_results,
            safeSearch="strict"
        )
        response = request.execute()
        
        videos = []
        for item in response.get("items", []):
            video_id = item["id"]["videoId"]
            
            # Check if transcript is available
            try:
                transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=["en"])
                duration = estimate_duration(transcript)
                
                if duration <= 180:  # max 3 minutes
                    videos.append({
                        "id": video_id,
                        "title": item["snippet"]["title"],
                        "channel": item["snippet"]["channelTitle"],
                        "thumbnail": item["snippet"]["thumbnails"]["medium"]["url"],
                        "duration": duration,
                        "topic": topic,
                        "url": f"https://www.youtube.com/watch?v={video_id}"
                    })
            except Exception:
                continue  # Skip videos without English transcript
        
        return videos
    
    except Exception as e:
        print(f"YouTube API error: {e}")
        return get_mock_videos(topic)

async def get_transcript(video_id: str) -> list:
    """Get transcript with timestamps for a video."""
    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=["en"])
        
        # Format for frontend (word-level timing approximation)
        formatted = []
        for entry in transcript:
            formatted.append({
                "text": entry["text"],
                "start": entry["start"],
                "duration": entry["duration"],
                "end": entry["start"] + entry["duration"]
            })
        
        return formatted
    except Exception as e:
        raise ValueError(f"Could not get transcript: {e}")

def estimate_duration(transcript: list) -> int:
    """Estimate video duration from transcript."""
    if not transcript:
        return 0
    last = transcript[-1]
    return int(last["start"] + last.get("duration", 0))

def get_mock_videos(topic: str) -> list:
    """Fallback mock videos when no API key is set."""
    # These are real videos with known good English transcripts
    mocks = {
        "tech": [
            {
                "id": "aircAruvnKk",
                "title": "But what is a Neural Network?",
                "channel": "3Blue1Brown",
                "thumbnail": f"https://img.youtube.com/vi/aircAruvnKk/mqdefault.jpg",
                "duration": 180,
                "topic": "tech",
                "url": "https://www.youtube.com/watch?v=aircAruvnKk"
            }
        ],
        "science": [
            {
                "id": "OWASCPo8GWE",
                "title": "Why is the Sky Blue?",
                "channel": "Veritasium",
                "thumbnail": f"https://img.youtube.com/vi/OWASCPo8GWE/mqdefault.jpg",
                "duration": 120,
                "topic": "science",
                "url": "https://www.youtube.com/watch?v=OWASCPo8GWE"
            }
        ]
    }
    return mocks.get(topic, mocks.get("tech", []))
