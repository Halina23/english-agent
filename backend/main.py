from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import conversation, listening, reading, speech

app = FastAPI(title="English Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(conversation.router, prefix="/conversation", tags=["conversation"])
app.include_router(listening.router, prefix="/listening", tags=["listening"])
app.include_router(reading.router, prefix="/reading", tags=["reading"])
app.include_router(speech.router, prefix="/speech", tags=["speech"])

@app.get("/health")
def health():
    return {"status": "ok"}
