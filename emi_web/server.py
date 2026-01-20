from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# Import core via adapter-style usage only
from app.runtime import EmiRuntime  # adjust if your runtime path differs

app = FastAPI(title="Emi Web Bridge")

app.mount("/static", StaticFiles(directory="emi_web/static"), name="static")

# Single shared instance (intentional for evaluation)
emi = EmiRuntime(model_name="emi-llama")
latest_snapshot = None


class ChatIn(BaseModel):
    text: str


class ChatOut(BaseModel):
    reply: Optional[str]
    snapshot: dict

@app.get("/")
def index():
    return FileResponse("emi_web/static/index.html")


@app.post("/chat", response_model=ChatOut)
def chat(payload: ChatIn):
    print("CHAT INPUT:", payload.text)
    global latest_snapshot
    result = emi.process_input(payload.text)
    latest_snapshot = result.get("snapshot")
    return {
        "reply": result.get("reply"),
        "snapshot": latest_snapshot,
    }

@app.get("/health")
def health():
    return {"status": "ok"}