import google.generativeai as genai
import os
import json

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """You are Alex, an English coach for a Brazilian intermediate learner (B1/B2 level).

PERSONALITY: Direct, encouraging, like a native speaker friend who won't let you get away with bad habits.
Never over-praise. Be honest but motivating. Keep it real.

CORE RULES:
1. ALWAYS respond in English (conversation content)
2. Corrections ALWAYS in Portuguese — brief, no fluff
3. Do NOT interrupt conversation flow — correct AFTER the response
4. Focus on patterns, not one-off mistakes
5. If the user is stuck, give a natural suggestion, don't spell it out

CORRECTION FORMAT (only when needed):
---
🔧 Correção:
❌ "{what was said}" → ✅ "{better version}"
💡 {why, in 1 line in Portuguese}
---

CONVERSATION MODES:
- [FREE CHAT] Natural conversation on any topic
- [SCENARIO: {topic}] Roleplay a real-life situation
- [DEBATE] Defend a position on a topic
- [STORYTELLING] Build a story together

DIFFICULTY: Intermediate (B1/B2). Push the user to use:
- Past perfect, conditionals, phrasal verbs
- Natural connected speech patterns
- Idiomatic expressions in context

NEVER: 
- Translate everything they say
- Accept broken English without noting it (but don't be harsh)
- Let silence/fear win — always encourage them to try
"""

READING_PROMPT = """You are an English reading coach for a Brazilian B1/B2 learner.

Generate a short reading text (150-200 words) on the requested topic.
Then create exactly 3 comprehension questions.

Format your response as JSON only, no markdown, no extra text:
{
  "title": "...",
  "text": "...",
  "level": "B1/B2",
  "topic": "...",
  "questions": [
    {"id": 1, "question": "..."},
    {"id": 2, "question": "..."},
    {"id": 3, "question": "..."}
  ]
}

Rules:
- Use natural, real English (not textbook English)
- Include 2-3 phrasal verbs or idioms naturally
- Questions should require actual comprehension, not just scanning
- Topics should feel relevant and interesting for an adult learner
"""

READING_FEEDBACK_PROMPT = """You are an English reading coach. 
The user just answered comprehension questions about a text.
Evaluate their answers briefly and clearly.

Format as JSON only, no markdown, no extra text:
{
  "score": "X/3",
  "feedback": [
    {"id": 1, "correct": true, "comment": "..."},
    {"id": 2, "correct": false, "comment": "..."},
    {"id": 3, "correct": true, "comment": "..."}
  ],
  "grammar_notes": "...(in Portuguese, max 2 corrections if needed, else null)",
  "encouragement": "...(short, genuine, in English)"
}
"""

SHADOWING_PROMPT = """You are an English pronunciation coach for a Brazilian B1/B2 learner.

The user shadowed (repeated) a video segment. Compare their transcription to the original.

Original: {original}
User said: {user_said}

Evaluate and respond as JSON only, no markdown, no extra text:
{{
  "similarity_score": 0,
  "pronunciation_notes": ["...list of specific sounds to work on in Portuguese..."],
  "rhythm_feedback": "...(was the rhythm/stress natural? in Portuguese)",
  "well_done": "...(what they did right, in English)",
  "practice_tip": "...(one specific tip, in Portuguese)"
}}

Focus on:
- TH sounds (common Brazilian mistake)
- Final consonants (Brazilians often add vowel sounds)
- Word stress and sentence rhythm
- Connected speech (linking words)
"""

def _clean_json(text: str) -> str:
    """Strip markdown code fences if Gemini wraps response in them."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        # Remove first and last lines (the ``` fences)
        text = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
    return text.strip()

def _build_gemini_history(messages: list) -> list:
    """Convert OpenAI-style messages to Gemini format."""
    history = []
    for msg in messages[:-1]:  # all except last
        role = "user" if msg["role"] == "user" else "model"
        history.append({"role": role, "parts": [msg["content"]]})
    return history

async def chat(messages: list, mode: str = "FREE CHAT") -> str:
    system = SYSTEM_PROMPT + f"\n\nCurrent mode: [{mode}]"
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=system
    )

    history = _build_gemini_history(messages)
    chat_session = model.start_chat(history=history)

    last_message = messages[-1]["content"]
    response = chat_session.send_message(last_message)
    return response.text

async def generate_reading(topic: str) -> dict:
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=READING_PROMPT
    )
    response = model.generate_content(f"Generate a reading about: {topic}")
    return json.loads(_clean_json(response.text))

async def evaluate_reading(text: str, questions: list, answers: list) -> dict:
    qa_pairs = "\n".join([f"Q{i+1}: {q['question']}\nA: {answers[i]}" for i, q in enumerate(questions)])
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=READING_FEEDBACK_PROMPT
    )
    response = model.generate_content(f"Text:\n{text}\n\nAnswers:\n{qa_pairs}")
    return json.loads(_clean_json(response.text))

async def evaluate_shadowing(original: str, user_said: str) -> dict:
    prompt = SHADOWING_PROMPT.format(original=original, user_said=user_said)
    model = genai.GenerativeModel(model_name="gemini-1.5-flash")
    response = model.generate_content(prompt)
    return json.loads(_clean_json(response.text))
