"""Diagnostic recording system with memory-safe history storage."""

import logging
from typing import List, Dict, Any, Optional
from diagnostics.observer import DiagnosticObserver

logger = logging.getLogger(__name__)


class DiagnosticRecorder(DiagnosticObserver):
    """
    Records emotional state snapshots with bounded memory.
    Long-running sessions won't consume unbounded memory.
    """
    
    def __init__(self, max_history: int = 1000):
        """
        Initialize recorder with optional memory limit.
        
        Args:
            max_history: Maximum number of snapshots to keep (0 = unlimited)
        """
        self.history: List[Dict[str, Any]] = []
        self.max_history = max_history

    def on_step(self, snapshot: Dict[str, Any]) -> None:
        """
        Record a new interaction step.
        
        Args:
            snapshot: Emotional state snapshot
        """
        if not isinstance(snapshot, dict):
            logger.warning(f"Invalid snapshot type: {type(snapshot)}")
            return
        
        # Store immutable copy
        self.history.append(snapshot.copy())
        
        # Enforce memory limit
        if self.max_history > 0 and len(self.history) > self.max_history:
            # Remove oldest entry
            removed = self.history.pop(0)
            logger.debug(f"Removed oldest snapshot, history size: {len(self.history)}")

    def get_history(self) -> List[Dict[str, Any]]:
        """
        Get full history of recorded snapshots.
        
        Returns:
            List of emotional state snapshots
        """
        return self.history.copy()
    
    def get_recent(self, n: int = 10) -> List[Dict[str, Any]]:
        """
        Get last n snapshots.
        
        Args:
            n: Number of recent snapshots to return
            
        Returns:
            Last n snapshots
        """
        return self.history[-n:].copy()
    
    def clear(self) -> None:
        """
        Clear all recorded history.
        """
        self.history.clear()
        logger.info("Cleared diagnostic history")
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get aggregate statistics about recorded session.
        
        Returns:
            Dictionary with statistics
        """
        if not self.history:
            return {"num_interactions": 0}
        
        # Calculate averages
        total_anger = sum(s.get("state", {}).get("anger_level", 0) for s in self.history)
        avg_anger = total_anger / len(self.history) if self.history else 0
        
        # Count response modes
        mode_counts = {}
        for snapshot in self.history:
            mode = snapshot.get("response_mode", "UNKNOWN")
            mode_counts[mode] = mode_counts.get(mode, 0) + 1
        
        return {
            "num_interactions": len(self.history),
            "avg_anger_level": avg_anger,
            "response_modes": mode_counts,
        }
