class EmotionalEngine:
    """
    Core emotional evolution engine.
    Pure logic. No I/O. No LLM. No dialogue.
    
    Enhanced with relationship-stage awareness:
    - Higher stages allow more vulnerability recovery
    - Higher stages soften anger dynamics slightly
    - Apologies are more effective at higher stages
    """
    def __init__(self, alpha=0.3, decay=0.05):
        # somoothing factor
        self.alpha = alpha

        # base decay rate 
        self.decay = decay

        # anger counters
        self.hostile_streak = 0
        self.calm_streak = 0
    
    def _compute_targets(self, state, signals, relationship_stage: int = 1):
        target = {
            "valence": state.valence,
            "arousal": state.arousal,
            "tension": state.tension,
            "vulnerability": state.vulnerability
        }

        # Stage-based modifiers
        # At higher stages, Emi is more emotionally responsive
        warmth_factor = 1.0 + (relationship_stage - 1) * 0.1  # 1.0, 1.1, 1.2, 1.3

        # --- polarity ---
        if signals.polarity == "negative":
            target["valence"] -= 0.4
            target["tension"] += 0.3

        elif signals.polarity == "positive":
            target["valence"] += 0.3 * warmth_factor

        # --- relation ---
        if signals.relation == "hostile":
            target["tension"] += 0.4
            target["vulnerability"] -= 0.2

        elif signals.relation == "apologetic":
            anger_scale = max(0.0, 1.0 - (state.anger_level * 0.5))
            # Apologies are more effective at higher stages
            apology_bonus = 1.0 + (relationship_stage - 1) * 0.15
            target["vulnerability"] += 0.3 * anger_scale * apology_bonus
            target["tension"] -= 0.2 * anger_scale * apology_bonus

        elif signals.relation == "caring":
            # At higher stages, caring input opens her up more
            target["vulnerability"] += 0.2 * warmth_factor

        # --- intensity ---
        if signals.intensity == "high":
            target["arousal"] += 0.3
        elif signals.intensity == "medium":
            target["arousal"] += 0.15

        return target
    # ----- anger update logic -----
    def _update_anger(self, state, signals):
        """
        Update anger_level based on interaction patterns.
        """

        # Hostility increases anger
        if signals.relation == "hostile":
            self.hostile_streak += 1
            self.calm_streak = 0
        elif signals.relation in ("neutral", "caring"):
            self.calm_streak += 1
            self.hostile_streak = 0
        else:
            self.calm_streak = 0
            self.hostile_streak = 0

        # Escalate anger on sustained hostility
        if self.hostile_streak >= 2:
            state.increase_anger()
            self.hostile_streak = 0

        # Decay anger only after sustained calm
        if self.calm_streak >= 4:
            state.decay_anger()
            self.calm_streak = 0

    #  ---- smoothing + decay logic ----
    def _apply_dynamics(self, state, target):
        """
        Smoothly move state toward target, then decay.
        """

        # --- smoothing ---
        for key in target:
            current = getattr(state, key)
            new = current + (target[key] - current) * self.alpha
            setattr(state, key, new)

        # --- decay toward baseline ---
        bias = state.anger_bias()
        decay_scale = bias["decay_scale"]

        for key, base in state.baseline.items():
            current = getattr(state, key)
            new = current + (base - current) * self.decay * decay_scale
            setattr(state, key, new)

    def update(self, state, signals, relationship_stage: int = 1) -> bool:
        """
        Advance emotional state by one interaction.
        
        Args:
            state: EmotionalState object to update
            signals: Signal object with polarity, intensity, relation
            relationship_stage: Current relationship stage (1-4)
            
        Returns:
            True if update was successful, False otherwise
        """
        try:
            # 1. Compute targets (stage-aware)
            target = self._compute_targets(state, signals, relationship_stage)

            # 2. Update anger dynamics
            self._update_anger(state, signals)

            # 3. Apply smoothing + decay
            self._apply_dynamics(state, target)

            # 4. Apply anger constraints
            state.apply_anger_constraints()

            # 5. Final clamp
            state.clamp()
            
            return True
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error during emotional update: {e}")
            return False
   