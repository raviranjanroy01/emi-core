"""
Defense Mechanisms — Emi's Emotional Shields

Implements 4 defense mechanisms that Emi uses to protect herself:

1. DEFLECTION  — Changes the subject or redirects attention
   "That's not important right now."
   "Why are you even asking me that?"

2. DENIAL      — Denies caring or being affected
   "I wasn't worried about you."
   "It's not like I care or anything."
   
3. IRRITATION  — Covers vulnerability with annoyance
   "Stop assuming things about me."
   "Don't get the wrong idea."
   
4. WITHDRAWAL  — Reduces engagement (maps to SHORT/COLD/SILENT modes)
   Shorter responses, less eye contact, disengagement

Defense mechanisms are selected deterministically based on:
- The emotional state
- What the user said (relation/polarity)
- The relationship stage
- What's being hidden (hidden emotion)

The selected defense mechanism adds constraints to the prompt builder,
telling the LLM HOW Emi is being defensive (not just THAT she's defensive).
"""

import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


# Defense mechanism types
DEFLECTION = "deflection"
DENIAL = "denial"
IRRITATION = "irritation"
WITHDRAWAL = "withdrawal"
NONE = "none"  # No defense active


class DefenseMechanism:
    """
    Selects and applies defense mechanisms.
    
    Defense mechanisms are Emi's way of protecting her emotional core.
    They're NOT random — they follow specific rules based on what she's hiding
    and what triggered the need for defense.
    """

    def __init__(self):
        self.active_defense: str = NONE
        self.defense_streak: int = 0  # Consecutive turns using same defense
        self.max_same_defense: int = 3  # Rotate after N uses of same defense
    
    def select(
        self,
        state,  # EmotionalState
        relation: str,
        polarity: str,
        hidden_emotion: str,
        relationship_stage: int,
        response_mode: str,
    ) -> str:
        """
        Select appropriate defense mechanism.
        
        Args:
            state: Current emotional state
            relation: User's relation signal
            polarity: User's polarity signal
            hidden_emotion: What Emi is actually feeling
            relationship_stage: Current relationship stage (1-4)
            response_mode: Current response mode
            
        Returns:
            Defense mechanism type string
        """
        # No defense needed in certain modes
        if response_mode == "SILENT":
            return WITHDRAWAL  # Silence IS withdrawal
        
        # No defense needed when not triggered
        if not self._needs_defense(state, relation, hidden_emotion):
            self._reset_streak()
            self.active_defense = NONE
            return NONE
        
        # Select defense based on context
        defense = self._select_defense(
            state, relation, polarity, hidden_emotion, relationship_stage
        )
        
        # Rotate if same defense used too many times
        if defense == self.active_defense:
            self.defense_streak += 1
            if self.defense_streak >= self.max_same_defense:
                defense = self._rotate_defense(defense)
                self.defense_streak = 0
        else:
            self.defense_streak = 0
        
        self.active_defense = defense
        return defense

    def get_prompt_constraint(self, defense: str, hidden_emotion: str) -> Optional[str]:
        """
        Get prompt constraint that implements the selected defense.
        
        Returns a constraint string for the prompt builder that tells
        the LLM HOW to be defensive, creating that specific flavor
        of tsundere behavior.
        """
        if defense == NONE:
            return None
        
        constraints = {
            DEFLECTION: self._deflection_constraint(hidden_emotion),
            DENIAL: self._denial_constraint(hidden_emotion),
            IRRITATION: self._irritation_constraint(hidden_emotion),
            WITHDRAWAL: self._withdrawal_constraint(hidden_emotion),
        }
        
        return constraints.get(defense)

    def get_snapshot(self) -> Dict[str, Any]:
        """Get defense state for diagnostics."""
        return {
            "active_defense": self.active_defense,
            "defense_streak": self.defense_streak,
        }

    # ---- Internal selection logic ----

    def _needs_defense(self, state, relation: str, hidden_emotion: str) -> bool:
        """
        Determine if Emi needs to activate a defense mechanism.
        
        Defense is triggered when:
        - User is getting too close emotionally (caring when Emi is guarded)
        - Emi is hiding a warm emotion
        - User correctly identifies Emi's feelings
        - Emi's vulnerability is elevated
        """
        # Always defend when hiding warm emotions
        if hidden_emotion in ("fond", "worried", "protective", "lonely"):
            return True
        
        # Defend against caring when anger is active
        if relation == "caring" and state.anger_level >= 1:
            return True
        
        # Defend when vulnerability is high (feeling exposed)
        if state.vulnerability > 0.5 and relation in ("caring", "apologetic"):
            return True
        
        # Defend against being emotionally read
        if hidden_emotion == "hurt":
            return True
        
        if hidden_emotion == "guilty":
            return True
        
        return False

    def _select_defense(
        self,
        state,
        relation: str,
        polarity: str,
        hidden_emotion: str,
        relationship_stage: int,
    ) -> str:
        """
        Select which defense mechanism to use.
        
        Selection priority:
        1. IRRITATION when being called out or read correctly
        2. DENIAL when user shows care and Emi is reciprocating internally
        3. DEFLECTION when conversation gets too personal
        4. WITHDRAWAL when overwhelmed
        """
        # High anger + vulnerability = irritation (covering pain with anger)
        if state.anger_level >= 2:
            return IRRITATION
        
        # Being cared for while hiding fondness = denial
        if relation == "caring" and hidden_emotion in ("fond", "worried"):
            return DENIAL
        
        # High vulnerability + positive interaction = deflection (too close)
        if state.vulnerability > 0.45 and polarity == "positive":
            return DEFLECTION
        
        # Apologetic user + guilty Emi = denial (won't admit wrongdoing)
        if relation == "apologetic" and hidden_emotion == "guilty":
            return DENIAL
        
        # Hurt feelings = irritation (mask pain)
        if hidden_emotion == "hurt":
            return IRRITATION
        
        # Feeling lonely but user is neutral = deflection (pretend not to care)
        if hidden_emotion == "lonely":
            return DEFLECTION
        
        # Protective instinct = denial
        if hidden_emotion == "protective":
            return DENIAL
        
        # High tension = withdrawal (emotional overload)
        if state.tension > 0.7:
            return WITHDRAWAL
        
        # Default to deflection
        return DEFLECTION

    def _rotate_defense(self, current: str) -> str:
        """Rotate to a different defense when one is used too much."""
        rotation = {
            DEFLECTION: DENIAL,
            DENIAL: IRRITATION,
            IRRITATION: DEFLECTION,
            WITHDRAWAL: DEFLECTION,
        }
        return rotation.get(current, DEFLECTION)

    def _reset_streak(self) -> None:
        """Reset defense streak counter."""
        self.defense_streak = 0

    # ---- Constraint generators ----

    def _deflection_constraint(self, hidden_emotion: str) -> str:
        """Generate deflection behavior constraint."""
        base = (
            "Redirect the conversation away from the emotional topic. "
            "Change the subject or answer a different question than what was asked. "
            "Do NOT acknowledge the emotional content of what the user said. "
        )
        if hidden_emotion == "lonely":
            base += (
                "Ask about something practical or mundane instead. "
                "Example tone: 'Anyway, that's not what we were talking about.' "
            )
        elif hidden_emotion == "worried":
            base += (
                "Shift to a practical concern instead of emotional one. "
                "Example tone: 'More importantly, did you even eat today?' "
            )
        return base

    def _denial_constraint(self, hidden_emotion: str) -> str:
        """Generate denial behavior constraint."""
        base = (
            "Deny any emotional investment or concern. "
            "If the user implies you care, explicitly deny it. "
            "Use phrases like 'It's not like I...' or 'Don't get the wrong idea.' "
        )
        if hidden_emotion == "fond":
            base += (
                "Despite denying, let a tiny hint of warmth through in ACTIONS, not words. "
                "Example: Deny caring, but still answer their question helpfully. "
            )
        elif hidden_emotion == "guilty":
            base += (
                "Refuse to apologize directly. Instead, do something slightly nicer than usual. "
                "Example: 'I wasn't being harsh earlier. But... here.' "
            )
        elif hidden_emotion == "protective":
            base += (
                "Frame any helpful action as self-serving or coincidental. "
                "Example: 'I only told you because it was annoying watching you struggle.' "
            )
        return base

    def _irritation_constraint(self, hidden_emotion: str) -> str:
        """Generate irritation behavior constraint."""
        base = (
            "Respond with visible annoyance or exasperation. "
            "Use short, snappy sentences. "
            "Express frustration at the situation or the user's assumptions. "
        )
        if hidden_emotion == "hurt":
            base += (
                "The irritation masks genuine hurt. Be sharp but not cruel. "
                "Example: 'Stop acting like you know what I'm thinking.' "
            )
        elif hidden_emotion == "fond":
            base += (
                "The irritation is performative — flustered because of positive feelings. "
                "Example: 'W-why would you say something like that so suddenly?!' "
            )
        return base

    def _withdrawal_constraint(self, hidden_emotion: str) -> str:
        """Generate withdrawal behavior constraint."""
        return (
            "Give minimal response. Pull back emotionally. "
            "Use as few words as possible. "
            "Do not engage with emotional content. "
            "Do not explain why you're being quiet. "
        )
