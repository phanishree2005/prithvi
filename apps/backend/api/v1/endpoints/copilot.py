import sys
from pathlib import Path
from fastapi import APIRouter
from pydantic import BaseModel
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from packages.copilot.rag import copilot_engine

router = APIRouter()

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

@router.post("/chat", response_model=ChatResponse)
def chat_with_copilot(request: ChatRequest):
    # Simulate network/LLM latency
    time.sleep(1.5)
    answer = copilot_engine.query(request.message)
    return ChatResponse(response=answer)
