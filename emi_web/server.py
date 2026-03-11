from fastapi import FastAPI, Request
from pydantic import BaseModel
from typing import Optional, Dict, Any
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
import threading

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import core
try:
    from app.runtime import EmiRuntime
except ImportError as e:
    logger.error(f"Failed to import EmiRuntime: {e}")
    raise

app = FastAPI(title="Emi Web Bridge")

# Add CORS middleware for security
app.add_middleware(
    CORSMiddleware,
    allow_origins=["localhost", "127.0.0.1"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Use absolute paths for static files
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
else:
    logger.warning(f"Static directory not found at {static_dir}")

# Thread-safe session management
class ChatSession:
    def __init__(self):
        self.lock = threading.RLock()
        self.snapshots: Dict[str, Any] = {}
        self.emi: Optional[EmiRuntime] = None
    
    def initialize(self, model_name: str):
        with self.lock:
            if self.emi is None:
                try:
                    self.emi = EmiRuntime(model_name=model_name)
                    logger.info(f"Initialized EmiRuntime with model: {model_name}")
                except Exception as e:
                    logger.error(f"Failed to initialize EmiRuntime: {e}")
                    raise
    
    def process_input(self, session_id: str, text: str) -> Dict[str, Any]:
        with self.lock:
            if self.emi is None:
                raise RuntimeError("EmiRuntime not initialized")
            try:
                result = self.emi.process_input(text)
                self.snapshots[session_id] = result.get("snapshot")
                return result
            except Exception as e:
                logger.error(f"Error processing input: {e}")
                return {"reply": "", "snapshot": {"error": str(e)}}
    
    def get_snapshot(self, session_id: str) -> Dict[str, Any]:
        with self.lock:
            return self.snapshots.get(session_id, {})

# Initialize session
session = ChatSession()
try:
    model_name = os.getenv("EMI_MODEL", "emi-llama")
    session.initialize(model_name)
except Exception as e:
    logger.error(f"Failed to initialize chat session: {e}")

class ChatIn(BaseModel):
    text: str

class ChatOut(BaseModel):
    reply: str
    snapshot: Dict[str, Any]

@app.get("/")
def index():
    index_file = Path(__file__).parent / "static" / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"error": "index.html not found"}

@app.post("/chat", response_model=ChatOut)
def chat(payload: ChatIn, request: Request):
    """Process user input and return response with emotional snapshot."""
    if not payload.text or not isinstance(payload.text, str):
        return ChatOut(reply="", snapshot={"error": "Invalid input"})
    
    session_id = request.client.host if request.client else "default"
    logger.info(f"[Session {session_id}] Input: {payload.text[:50]}...")
    
    try:
        result = session.process_input(session_id, payload.text)
        snapshot = result.get("snapshot", {})
        
        # Validate response
        reply = result.get("reply") or ""
        if not isinstance(reply, str):
            reply = str(reply) if reply is not None else ""
        if not isinstance(snapshot, dict):
            snapshot = {}
            
        return ChatOut(reply=reply, snapshot=snapshot)
    except Exception as e:
        logger.error(f"[Session {session_id}] Error: {e}")
        return ChatOut(reply="", snapshot={"error": str(e)})

@app.get("/health")
def health():
    """Health check endpoint."""
    state_info = {}
    if session.emi:
        state_info = session.emi.get_state_snapshot()
    return {
        "status": "ok",
        "model": os.getenv("EMI_MODEL", "emi-llama"),
        "state": state_info,
    }

@app.on_event("shutdown")
def shutdown_event():
    """Save memory on server shutdown."""
    if session.emi:
        try:
            session.emi.shutdown()
            logger.info("Emi runtime shutdown complete")
        except Exception as e:
            logger.error(f"Shutdown error: {e}")