"""Response mode policy based on emotional state and relationship stage."""

from typing import Optional


class ResponsePolicy:
    """
    Determines how Emi is allowed to respond,
    based on emotional state and relationship depth.
    
    Response modes:
    - NORMAL: Standard conversational response
    - SHORT: Curt, minimal response
    - COLD: Single-word or very short response
    - REFUSAL: Refuses to engage (one-time only)
    - SILENT: No response at all
    
    Relationship stage modifies de-escalation speed:
    - Stage 1: Slow de-escalation (4 calm steps to drop a mode)
    - Stage 2: Standard (3 calm steps)
    - Stage 3: Faster (2 calm steps, more forgiving)
    - Stage 4: Fastest (2 calm steps, rarely goes fully silent)
    """
    
    def __init__(self):
        self.last_mode: str = "NORMAL"
        self.calm_steps: int = 0
        self.refusal_used: bool = False
    
    def reset(self) -> None:
        """Reset policy state to default."""
        self.last_mode = "NORMAL"
        self.calm_steps = 0
        self.refusal_used = False

    def decide(
        self,
        state,
        signals,
        last_user_relation: Optional[str],
        relationship_stage: int = 1,
    ) -> str:
        """
        Decide response mode based on emotional state and relationship.
        
        Args:
            state: Current emotional state
            signals: Current interaction signals
            last_user_relation: Previous interaction relation type
            relationship_stage: Current relationship stage (1-4)
            
        Returns:
            Response mode string (NORMAL, SHORT, COLD, REFUSAL, or SILENT)
        """
        anger = state.anger_level
        tension = state.tension

        # ------ Escalation (fast) -----
        if anger >= 3:
            mode = "SILENT"

            # At higher stages, Emi is less likely to go fully silent
            # (she cares enough to at least say something cold)
            if relationship_stage >= 3 and signals.relation != "hostile":
                mode = "COLD"

            # Neutral poking AFTER hostility → cold defense
            if signals.relation == "neutral" and last_user_relation == "hostile":
                mode = "COLD"

            # One-time refusal on direct hostility
            if signals.relation == "hostile" and not self.refusal_used:
                self.refusal_used = True
                mode = "REFUSAL"

        elif anger == 2:
            mode = "COLD"
        
        elif anger == 1:
            mode = "SHORT"

        else:
            mode = "NORMAL"
    
        # ----- De-escalation (slow, gated, stage-dependent) -----
        calm_threshold = self._calm_threshold(relationship_stage)
        
        if mode == "NORMAL":
            if self.last_mode in ("SHORT", "COLD"):
                self.calm_steps += 1
                if self.calm_steps < calm_threshold:
                    mode = self.last_mode  # Hold previous restrictive mode
            else:
                self.calm_steps = 0
        else:
            self.calm_steps = 0

        # ----- Silence dominance -----
        if self.last_mode == "SILENT" and mode != "NORMAL":
            mode = "SILENT"
        
        # ----- Reset refusal only after full calm -----
        if anger == 0 and mode == "NORMAL":
            self.refusal_used = False
        
        self.last_mode = mode
        return mode

    @staticmethod
    def _calm_threshold(stage: int) -> int:
        """
        How many calm steps needed before de-escalation.
        
        Higher stages = faster forgiveness (she cares).
        Lower stages = slower forgiveness (hasn't earned trust).
        """
        thresholds = {
            1: 4,   # Stranger: very slow to forgive
            2: 3,   # Familiar: standard
            3: 2,   # Attached: forgives faster
            4: 2,   # Trusted: forgives fast
        }
        return thresholds.get(stage, 3)