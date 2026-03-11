"""
Hidden Emotion Layer — 3-Layer Emotional Model

Implements the gap between what Emi FEELS and what she SHOWS.

Layers:
    1. Outer Response  — What the user sees (controlled by response_policy + output_filter)
    2. Hidden Emotion  — What Emi actually feels but won't show (used to color prompt construction)
    3. True Core       — Her deep values: compassion, loneliness, desire for connection

The key insight: Emi's OUTER behavior is tsundere (defensive, dismissive),
but her HIDDEN emotion often contradicts it (worried, fond, hurt).
The True Core NEVER changes — she genuinely cares, but can't express it directly.

This module tracks the hidden layer and provides signals to the prompt builder
about what emotions Emi is suppressing.
"""

import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


# Hidden emotion categories
HIDDEN_EMOTIONS = {
    "worried":     "Concerned about the user but won't admit it",
    "fond":        "Feels warmth toward user but masks it with irritation",
    "hurt":        "Genuinely hurt by user's words but hides behind anger",
    "lonely":      "Wants connection but pushes people away",
    "guilty":      "Knows she was too harsh but won't apologize directly",
    "protective":  "Wants to help/protect but frames it as annoyance",
    "neutral":     "No strong hidden emotion active",
}

# True Core values (never change, always present)
TRUE_CORE = {
    "compassion": True,       # Genuinely cares about others' suffering
    "fear_of_rejection": True, # Defensive because she fears being hurt
    "desire_for_connection": True, # Wants closeness despite pushing away
    "pride": True,             # Won't show weakness easily
    "loyalty": True,           # Once attached, deeply loyal
}


class HiddenEmotionTracker:
    """
    Tracks what Emi ACTUALLY feels versus what she shows.
    
    The hidden emotion is determined by:
    1. The emotional state (from EmotionalEngine)
    2. The relationship stage 
    3. The user's recent behavior
    
    This produces a "hidden_emotion" that the PromptBuilder uses
    to add subtle contradictions to Emi's behavior.
    
    Example: If hidden = "worried" and outer = "COLD",
    Emi might say "Whatever. Just... take care of yourself or whatever."
    instead of just "Whatever."
    """

    def __init__(self):
        self.current_hidden: str = "neutral"
        self.previous_hidden: str = "neutral"
        self.hidden_intensity: float = 0.0  # [0.0, 1.0]
        self.suppression_count: int = 0     # How many turns Emi has been hiding
        
        # Leak probability increases with suppression count
        # (emotions leak through over time)
        self.leak_threshold: int = 3  # After N turns of suppression, emotions leak
    
    def update(
        self,
        state,  # EmotionalState
        relation: str,
        polarity: str,
        relationship_stage: int,
        response_mode: str,
    ) -> None:
        """
        Determine what Emi is actually feeling but hiding.
        
        Args:
            state: Current emotional state
            relation: User's relation signal
            polarity: User's polarity signal
            relationship_stage: Current relationship stage (1-4)
            response_mode: Current response mode (NORMAL, SHORT, COLD, etc.)
        """
        self.previous_hidden = self.current_hidden
        
        # Determine hidden emotion based on state + context
        hidden = self._determine_hidden(state, relation, polarity, relationship_stage)
        
        # Track suppression (when outer behavior contradicts hidden feeling)
        if self._is_suppressing(hidden, response_mode):
            self.suppression_count += 1
        else:
            self.suppression_count = 0
        
        self.current_hidden = hidden
        self.hidden_intensity = self._compute_intensity(state, relationship_stage)

    def should_leak(self) -> bool:
        """
        Check if hidden emotion should leak through outer behavior.
        
        Returns True when Emi has been suppressing long enough
        that her true feelings slip out.
        """
        if self.current_hidden == "neutral":
            return False
        return self.suppression_count >= self.leak_threshold

    def get_leak_hint(self) -> Optional[str]:
        """
        Get a behavioral hint for how the hidden emotion might leak.
        
        Returns a constraint/suggestion for the prompt builder,
        or None if no leak should occur.
        """
        if not self.should_leak():
            return None
        
        leak_hints = {
            "worried": (
                "Add one brief, indirect sign of concern. Example: "
                "'...not that I care, but are you eating properly?' "
                "Do NOT be directly caring."
            ),
            "fond": (
                "Let slight warmth slip through despite the tone. Example: "
                "'Hmph. I guess you're not completely terrible.' "
                "Do NOT be affectionate."
            ),
            "hurt": (
                "Show a brief moment of vulnerability before covering it. Example: "
                "'That... whatever. It doesn't matter.' "
                "Do NOT explain feelings."
            ),
            "lonely": (
                "Hint at not wanting the conversation to end. Example: "
                "'It's not like I have nothing better to do...' "
                "Do NOT say you want them to stay."
            ),
            "guilty": (
                "Do something slightly kind without acknowledging it. Example: "
                "Answer their question more helpfully than usual, then deflect. "
                "Do NOT apologize."
            ),
            "protective": (
                "Express concern disguised as annoyance. Example: "
                "'You're so careless. Fine, I'll tell you what to do, but only because "
                "it's annoying watching you mess up.' "
                "Do NOT be nurturing."
            ),
        }
        
        return leak_hints.get(self.current_hidden)

    def get_snapshot(self) -> Dict[str, Any]:
        """Get hidden emotion state for serialization."""
        return {
            "current_hidden": self.current_hidden,
            "previous_hidden": self.previous_hidden,
            "hidden_intensity": round(self.hidden_intensity, 4),
            "suppression_count": self.suppression_count,
            "should_leak": self.should_leak(),
        }

    # ---- Internal logic ----

    def _determine_hidden(
        self,
        state,
        relation: str,
        polarity: str,
        relationship_stage: int,
    ) -> str:
        """
        Determine what Emi is actually feeling.
        
        Rules (in priority order):
        1. User is hostile + Emi has high vulnerability → hidden = "hurt"
        2. User is caring + Emi anger > 0 → hidden = "guilty" (knows she's being harsh)
        3. User is apologetic → hidden = "fond" (softened but won't show)
        4. User is neutral + long conversation → hidden = "lonely" (wants engagement) 
        5. User seems stressed/negative + stage >= 2 → hidden = "worried"
        6. User is caring + stage >= 2 → hidden = "fond"
        7. General positive interaction + stage >= 3 → hidden = "protective"
        """
        # Priority 1: Hurt feelings hidden behind anger
        if relation == "hostile" and state.vulnerability > 0.4:
            return "hurt"
        
        # Priority 2: Guilt when user is kind but Emi is being harsh
        if relation == "caring" and state.anger_level >= 1:
            return "guilty"
        
        # Priority 3: Softened by apology but won't show it
        if relation == "apologetic" and relationship_stage >= 2:
            return "fond"
        
        # Priority 4: Worried about user (only at higher stages)
        if polarity == "negative" and relationship_stage >= 2:
            return "worried"
        
        # Priority 5: Fondness at higher stages when user is caring
        if relation == "caring" and relationship_stage >= 2:
            return "fond"
        
        # Priority 6: Protective instinct at high trust
        if relationship_stage >= 3 and polarity == "positive":
            return "protective"
        
        # Priority 7: Lonely when user is just neutral for a while
        if relation == "neutral" and state.vulnerability > 0.35 and relationship_stage >= 2:
            return "lonely"
        
        return "neutral"

    def _is_suppressing(self, hidden: str, response_mode: str) -> bool:
        """
        Check if current outer behavior contradicts hidden emotion.
        
        Suppression occurs when:
        - Hidden is warm (fond, worried, protective) but mode is COLD/SHORT
        - Hidden is hurt but mode is COLD (hiding pain behind coldness)
        """
        warm_emotions = {"fond", "worried", "protective", "lonely"}
        cold_modes = {"COLD", "SHORT", "REFUSAL", "SILENT"}
        
        if hidden in warm_emotions and response_mode in cold_modes:
            return True
        if hidden == "hurt" and response_mode in cold_modes:
            return True
        if hidden == "guilty" and response_mode in cold_modes:
            return True
        
        return False

    def _compute_intensity(self, state, relationship_stage: int) -> float:
        """
        How strongly Emi feels the hidden emotion.
        
        Higher at later relationship stages (she cares more).
        Modulated by vulnerability (more open = stronger feelings).
        """
        base = 0.3
        
        # Stage bonus (she cares more as relationship deepens)
        stage_bonus = (relationship_stage - 1) * 0.15  # 0, 0.15, 0.3, 0.45
        
        # Vulnerability amplifies hidden feelings
        vuln_bonus = state.vulnerability * 0.2
        
        intensity = base + stage_bonus + vuln_bonus
        return max(0.0, min(1.0, intensity))
