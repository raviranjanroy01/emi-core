"""
Long-Term Memory — Persistent Knowledge Store

Persists across sessions via JSON file. Stores:
- Relationship stage and trust progression
- User facts (name, preferences, key events)
- Emotional history summary (not raw data)
- Session count and total interaction count

The long-term memory is the reason Emi can "remember" the user
across restarts. It's what makes the relationship feel continuous.

Design: Simple JSON file — no database, no complexity.
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

DEFAULT_DATA_DIR = Path(__file__).parent / "data"
DEFAULT_FILE = DEFAULT_DATA_DIR / "long_term_memory.json"


class LongTermMemory:
    """
    Persistent memory store for cross-session continuity.
    
    Saves to and loads from a JSON file.
    Stores relationship progress, user facts, and session history.
    """

    def __init__(self, filepath: Optional[Path] = None):
        self.filepath = filepath or DEFAULT_FILE
        
        # Core persistent data
        self.user_name: Optional[str] = None
        self.session_count: int = 0
        self.total_interactions: int = 0
        self.first_meeting: Optional[str] = None
        self.last_session: Optional[str] = None
        
        # Relationship data (synced with RelationshipTracker)
        self.relationship_data: Dict[str, Any] = {}
        
        # User facts learned over time
        self.user_facts: Dict[str, str] = {}
        
        # Key emotional events worth remembering
        self.emotional_events: List[Dict[str, Any]] = []
        self.max_events: int = 50  # Keep last 50 significant events
        
        # Session summaries (one per session)
        self.session_summaries: List[Dict[str, Any]] = []
        self.max_summaries: int = 20  # Keep last 20 session summaries

    # ---- Persistence ----

    def save(self) -> bool:
        """
        Save long-term memory to JSON file.
        
        Returns:
            True if save was successful
        """
        try:
            # Ensure directory exists
            self.filepath.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                "user_name": self.user_name,
                "session_count": self.session_count,
                "total_interactions": self.total_interactions,
                "first_meeting": self.first_meeting,
                "last_session": self.last_session,
                "relationship": self.relationship_data,
                "user_facts": self.user_facts,
                "emotional_events": self.emotional_events[-self.max_events:],
                "session_summaries": self.session_summaries[-self.max_summaries:],
            }
            
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Long-term memory saved to {self.filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save long-term memory: {e}")
            return False

    def load(self) -> bool:
        """
        Load long-term memory from JSON file.
        
        Returns:
            True if load was successful (False = new user, no file)
        """
        if not self.filepath.exists():
            logger.info("No existing long-term memory found — new user")
            self.first_meeting = datetime.now().isoformat()
            return False
        
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            self.user_name = data.get("user_name")
            self.session_count = data.get("session_count", 0)
            self.total_interactions = data.get("total_interactions", 0)
            self.first_meeting = data.get("first_meeting")
            self.last_session = data.get("last_session")
            self.relationship_data = data.get("relationship", {})
            self.user_facts = data.get("user_facts", {})
            self.emotional_events = data.get("emotional_events", [])
            self.session_summaries = data.get("session_summaries", [])
            
            logger.info(
                f"Long-term memory loaded: user={self.user_name}, "
                f"sessions={self.session_count}, "
                f"interactions={self.total_interactions}"
            )
            return True
            
        except Exception as e:
            logger.error(f"Failed to load long-term memory: {e}")
            return False

    # ---- User facts ----

    def learn_fact(self, key: str, value: str) -> None:
        """
        Store a fact about the user.
        
        Args:
            key: Fact category (e.g., "name", "hobby", "job")
            value: Fact value
        """
        old = self.user_facts.get(key)
        self.user_facts[key] = value
        
        if key == "name":
            self.user_name = value
        
        if old and old != value:
            logger.info(f"Updated user fact: {key}: {old} → {value}")
        else:
            logger.info(f"Learned user fact: {key} = {value}")

    def get_fact(self, key: str) -> Optional[str]:
        """Get a stored fact about the user."""
        return self.user_facts.get(key)

    def get_all_facts(self) -> Dict[str, str]:
        """Get all known user facts."""
        return dict(self.user_facts)

    # ---- Emotional events ----

    def record_event(self, event_type: str, description: str, context: Dict[str, Any] = None) -> None:
        """
        Record a significant emotional event.
        
        These are key moments worth remembering:
        - First time user showed care
        - User's sincere apology
        - Major argument
        - Relationship stage change
        - First time Emi showed vulnerability
        
        Args:
            event_type: Type of event (e.g., "stage_change", "apology", "conflict")
            description: Readable description
            context: Additional context data
        """
        event = {
            "timestamp": datetime.now().isoformat(),
            "type": event_type,
            "description": description,
            "context": context or {},
        }
        self.emotional_events.append(event)
        
        # Trim
        if len(self.emotional_events) > self.max_events:
            self.emotional_events = self.emotional_events[-self.max_events:]

    # ---- Session management ----

    def start_session(self) -> None:
        """Called when a new session begins."""
        self.session_count += 1
        self.last_session = datetime.now().isoformat()

    def end_session(self, session_interactions: int, final_state: Dict[str, Any]) -> None:
        """
        Called when a session ends.
        
        Args:
            session_interactions: Number of interactions this session
            final_state: Final emotional state snapshot
        """
        self.total_interactions += session_interactions
        
        summary = {
            "session_number": self.session_count,
            "timestamp": datetime.now().isoformat(),
            "interactions": session_interactions,
            "final_state": final_state,
        }
        self.session_summaries.append(summary)
        
        # Trim
        if len(self.session_summaries) > self.max_summaries:
            self.session_summaries = self.session_summaries[-self.max_summaries:]
        
        self.save()

    # ---- Relationship sync ----

    def save_relationship(self, relationship_snapshot: Dict[str, Any]) -> None:
        """Save relationship tracker state for persistence."""
        self.relationship_data = relationship_snapshot

    def get_relationship(self) -> Dict[str, Any]:
        """Get saved relationship data to restore tracker."""
        return self.relationship_data

    # ---- Context for prompts ----

    def get_context_summary(self) -> str:
        """
        Build a context string about the user for prompt injection.
        
        Returns facts Emi "remembers" about the user.
        """
        parts = []
        
        if self.user_name:
            parts.append(f"The user's name is {self.user_name}.")
        
        if self.session_count > 1:
            parts.append(f"You have talked {self.session_count} times before.")
        
        # Include user facts
        fact_parts = []
        for key, value in self.user_facts.items():
            if key != "name":  # Already handled
                fact_parts.append(f"{key}: {value}")
        
        if fact_parts:
            parts.append("What you know about the user: " + "; ".join(fact_parts) + ".")
        
        return " ".join(parts)

    def get_snapshot(self) -> Dict[str, Any]:
        """Get full memory state for diagnostics."""
        return {
            "user_name": self.user_name,
            "session_count": self.session_count,
            "total_interactions": self.total_interactions,
            "facts_count": len(self.user_facts),
            "events_count": len(self.emotional_events),
            "relationship_stage": self.relationship_data.get("stage", 1),
        }
