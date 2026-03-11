"""
Memory Arbitrator — Coordinates Short-Term and Long-Term Memory

This is the single access point for the runtime to interact with memory.
It coordinates:
- Loading/saving long-term memory on session start/end
- Feeding exchanges to short-term memory
- Extracting user facts from conversation
- Syncing relationship state with long-term storage
- Providing combined context to prompt builder
"""

import re
import logging
from typing import Dict, Any, Optional
from pathlib import Path

from memory.short_term import ShortTermMemory
from memory.long_term import LongTermMemory

logger = logging.getLogger(__name__)


class MemoryArbitrator:
    """
    Unified memory coordinator.
    
    The runtime talks to THIS class, not to short/long-term memory directly.
    """

    def __init__(self, memory_dir: Optional[Path] = None):
        self.short_term = ShortTermMemory()
        
        filepath = None
        if memory_dir:
            filepath = memory_dir / "long_term_memory.json"
        self.long_term = LongTermMemory(filepath=filepath)
        
        # Track session
        self._session_interactions: int = 0

    # ---- Session lifecycle ----

    def start_session(self) -> Dict[str, Any]:
        """
        Initialize memory for a new session.
        
        Returns:
            Dict with loaded state info (relationship_data, user_name, etc.)
        """
        # Load long-term memory from disk
        existed = self.long_term.load()
        self.long_term.start_session()
        
        # Clear short-term (fresh session)
        self.short_term.clear()
        self._session_interactions = 0
        
        info = {
            "returning_user": existed,
            "user_name": self.long_term.user_name,
            "session_count": self.long_term.session_count,
            "relationship_data": self.long_term.get_relationship(),
        }
        
        if existed:
            logger.info(
                f"Returning user: {self.long_term.user_name}, "
                f"session #{self.long_term.session_count}"
            )
        else:
            logger.info("New user — first session")
        
        return info

    def end_session(self, final_state: Dict[str, Any], relationship_snapshot: Dict[str, Any]) -> None:
        """
        Save all memory at session end.
        
        Args:
            final_state: Final emotional state snapshot
            relationship_snapshot: Current relationship tracker state
        """
        # Save relationship state
        self.long_term.save_relationship(relationship_snapshot)
        
        # End session in long-term
        self.long_term.end_session(self._session_interactions, final_state)
        
        logger.info(
            f"Session ended. {self._session_interactions} interactions saved. "
            f"Total: {self.long_term.total_interactions}"
        )

    # ---- Per-interaction ----

    def record_exchange(
        self,
        user_text: str,
        emi_reply: str,
        emotion_snapshot: Dict[str, Any],
        response_mode: str,
        signals: Dict[str, str],
    ) -> None:
        """
        Record one exchange in both short-term and long-term memory.
        
        Args:
            user_text: What the user said
            emi_reply: What Emi responded
            emotion_snapshot: Current emotional state
            response_mode: Response mode used
            signals: Extracted signals (polarity, intensity, relation)
        """
        # Short-term: full exchange
        self.short_term.add_exchange(user_text, emi_reply, emotion_snapshot, response_mode)
        
        # Track session counter
        self._session_interactions += 1
        
        # Try to extract facts from user text
        self._extract_facts(user_text)
        
        # Record significant events
        self._check_for_events(user_text, emi_reply, signals, response_mode)

    # ---- Context for prompt builder ----

    def get_conversation_context(self, recent_count: int = 5) -> str:
        """
        Get combined conversation context for prompt injection.
        
        Returns:
            Formatted context string with recent exchanges and user facts
        """
        parts = []
        
        # Long-term context (user facts, session count)
        lt_context = self.long_term.get_context_summary()
        if lt_context:
            parts.append(lt_context)
        
        # Short-term context (recent exchanges)
        st_context = self.short_term.get_context_string(recent_count)
        if st_context:
            parts.append(st_context)
        
        return "\n".join(parts)

    def get_user_name(self) -> Optional[str]:
        """Get the user's name if known."""
        return self.long_term.user_name

    def is_returning_user(self) -> bool:
        """Check if this user has talked to Emi before."""
        return self.long_term.session_count > 1

    def get_session_count(self) -> int:
        """Get total number of sessions."""
        return self.long_term.session_count

    # ---- Fact extraction ----

    def _extract_facts(self, user_text: str) -> None:
        """
        Try to extract facts about the user from their message.
        
        Simple pattern matching — not LLM-based.
        """
        text = user_text.strip()
        lower = text.lower()
        
        # Name extraction
        name_patterns = [
            r"(?:my name is|i'm |i am |call me |they call me )([A-Za-z]+)",
            r"(?:name'?s? )([A-Za-z]+)",
        ]
        for pattern in name_patterns:
            match = re.search(pattern, lower)
            if match:
                name = match.group(1).strip().capitalize()
                if len(name) >= 2 and name.lower() not in ("emi", "an", "is", "am", "the"):
                    self.long_term.learn_fact("name", name)
                    break
        
        # Hobby/interest detection
        hobby_patterns = [
            r"i (?:like|love|enjoy) (?:to |doing )?(\w+(?:\s+\w+)?)",
            r"my hobby is (\w+(?:\s+\w+)?)",
        ]
        for pattern in hobby_patterns:
            match = re.search(pattern, lower)
            if match:
                hobby = match.group(1).strip()
                if len(hobby) >= 3:
                    self.long_term.learn_fact("hobby", hobby)
                    break
        
        # Job/role detection
        job_patterns = [
            r"i (?:work as|am) (?:a |an )?(\w+(?:\s+\w+)?)",
            r"i'm (?:a |an )?(\w+(?:\s+\w+)?(?:student|developer|engineer|designer|teacher|doctor))",
        ]
        for pattern in job_patterns:
            match = re.search(pattern, lower)
            if match:
                role = match.group(1).strip()
                if len(role) >= 3:
                    self.long_term.learn_fact("role", role)
                    break

    def _check_for_events(
        self,
        user_text: str,
        emi_reply: str,
        signals: Dict[str, str],
        response_mode: str,
    ) -> None:
        """Record significant emotional events."""
        # First interaction ever
        if self.long_term.total_interactions == 0 and self._session_interactions == 1:
            self.long_term.record_event(
                "first_meeting",
                "First time talking to this user",
                {"user_said": user_text[:100]},
            )
        
        # User apologized
        if signals.get("relation") == "apologetic":
            self.long_term.record_event(
                "apology",
                f"User apologized: {user_text[:80]}",
            )
        
        # User showed care
        if signals.get("relation") == "caring":
            self.long_term.record_event(
                "user_caring",
                f"User showed care: {user_text[:80]}",
            )
        
        # Emi went silent (significant emotional event)
        if response_mode == "SILENT":
            self.long_term.record_event(
                "emi_silent",
                "Emi chose silence",
                {"user_said": user_text[:80]},
            )

    def get_diagnostics(self) -> Dict[str, Any]:
        """Get full memory diagnostics."""
        return {
            "short_term": {
                "exchanges": self.short_term.size,
                "max_size": self.short_term.max_size,
            },
            "long_term": self.long_term.get_snapshot(),
            "session_interactions": self._session_interactions,
        }
