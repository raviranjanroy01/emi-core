"""
Short-Term Memory — Session Context Buffer

Maintains a rolling window of recent exchanges within the current session.
Provides conversation context to the prompt builder so Emi can reference
what was just said without needing the LLM to "remember."

Features:
- Fixed-size rolling buffer (default 15 exchanges)
- Each exchange stores: user text, Emi reply, emotional snapshot, timestamp
- Provides formatted context string for prompt injection
- Persistence to JSON between sessions (via Arbitrator)
"""

import logging
from datetime import datetime
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

DEFAULT_MAX_SIZE = 15


class ShortTermMemory:
    """
    Rolling buffer of recent conversation exchanges.
    
    This is the "working memory" — Emi can reference what was said
    in the last N exchanges to maintain conversational coherence.
    """

    def __init__(self, max_size: int = DEFAULT_MAX_SIZE):
        self.max_size = max_size
        self.exchanges: List[Dict[str, Any]] = []

    def add_exchange(
        self,
        user_text: str,
        emi_reply: str,
        emotion_snapshot: Dict[str, Any],
        response_mode: str,
    ) -> None:
        """
        Record one exchange.
        
        Args:
            user_text: What the user said
            emi_reply: What Emi responded (may be empty for SILENT)
            emotion_snapshot: Emotional state at time of response
            response_mode: Response mode used
        """
        exchange = {
            "timestamp": datetime.now().isoformat(),
            "user_text": user_text,
            "emi_reply": emi_reply,
            "emotion": emotion_snapshot,
            "response_mode": response_mode,
        }
        
        self.exchanges.append(exchange)
        
        # Trim to max size
        if len(self.exchanges) > self.max_size:
            self.exchanges = self.exchanges[-self.max_size:]

    def get_recent(self, count: int = 5) -> List[Dict[str, Any]]:
        """Get the N most recent exchanges."""
        return self.exchanges[-count:]

    def get_context_string(self, count: int = 5) -> str:
        """
        Build a formatted context string for prompt injection.
        
        Returns a condensed summary of recent exchanges that the
        prompt builder can append to the system prompt.
        """
        recent = self.get_recent(count)
        if not recent:
            return ""
        
        lines = ["Recent conversation:"]
        for ex in recent:
            user = ex.get("user_text", "")
            reply = ex.get("emi_reply", "[silent]")
            if not reply:
                reply = "[silent]"
            lines.append(f"User: {user}")
            lines.append(f"Emi: {reply}")
        
        return "\n".join(lines)

    def get_user_topics(self) -> List[str]:
        """
        Extract topics/themes from recent user messages.
        Basic keyword extraction for memory context.
        """
        topics = []
        for ex in self.exchanges:
            text = ex.get("user_text", "").lower()
            # Simple topic extraction — track what user talks about
            if any(w in text for w in ["name", "call me", "i'm ", "i am "]):
                topics.append("self_introduction")
            if any(w in text for w in ["sorry", "apologize", "my bad"]):
                topics.append("apology")
            if any(w in text for w in ["how are you", "you okay", "are you alright"]):
                topics.append("concern_for_emi")
            if any(w in text for w in ["help", "can you", "please"]):
                topics.append("request")
            if any(w in text for w in ["feel", "sad", "happy", "angry", "stressed"]):
                topics.append("emotional_sharing")
        return list(set(topics))

    def count_response_modes(self) -> Dict[str, int]:
        """Count how many times each response mode was used in session."""
        counts: Dict[str, int] = {}
        for ex in self.exchanges:
            mode = ex.get("response_mode", "NORMAL")
            counts[mode] = counts.get(mode, 0) + 1
        return counts

    def was_recently_silent(self, lookback: int = 3) -> bool:
        """Check if Emi was silent in recent exchanges."""
        recent = self.get_recent(lookback)
        return any(ex.get("response_mode") == "SILENT" for ex in recent)

    def was_recently_cold(self, lookback: int = 3) -> bool:
        """Check if Emi was cold/short in recent exchanges."""
        recent = self.get_recent(lookback)
        return any(ex.get("response_mode") in ("COLD", "SHORT") for ex in recent)

    def clear(self) -> None:
        """Clear all exchanges (new session)."""
        self.exchanges.clear()

    def to_dict(self) -> Dict[str, Any]:
        """Serialize for saving."""
        return {
            "max_size": self.max_size,
            "exchanges": self.exchanges,
        }

    def load_from_dict(self, data: Dict[str, Any]) -> None:
        """Load from saved data."""
        self.max_size = data.get("max_size", DEFAULT_MAX_SIZE)
        self.exchanges = data.get("exchanges", [])
        # Trim if needed
        if len(self.exchanges) > self.max_size:
            self.exchanges = self.exchanges[-self.max_size:]
    
    @property
    def size(self) -> int:
        """Number of exchanges in memory."""
        return len(self.exchanges)
