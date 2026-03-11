"""
Emotional Gates and Constraints
Enforces hard limits on emotional state to prevent contradictory states.
"""

class EmotionalGates:
    """
    Hard constraints on emotional state.
    Prevents impossible emotional combinations.
    """
    
    @staticmethod
    def clamp_value(value: float, min_val: float = 0.0, max_val: float = 1.0) -> float:
        """
        Clamp a value to valid range.
        
        Args:
            value: Value to clamp
            min_val: Minimum allowed value
            max_val: Maximum allowed value
            
        Returns:
            Clamped value
        """
        return max(min_val, min(max_val, value))
    
    @staticmethod
    def apply_anger_constraints(state) -> None:
        """
        Apply anger-based constraints to emotional state.
        
        Rules:
        - High anger (>0.7) → reduced vulnerability (defended)
        - High anger (>0.8) → increased tension (stressed)
        - Very high anger (>0.9) → reduced valence (negative)
        
        Args:
            state: EmotionalState object to constrain (modified in-place)
        """
        anger = state.anger_level
        
        # High anger reduces vulnerability (defend against hurt)
        if anger > 0.7:
            state.vulnerability *= (1.0 - (anger - 0.7) * 0.5)  # Scale down
        
        # High anger increases tension (stress response)
        if anger > 0.8:
            state.tension = min(1.0, state.tension + (anger - 0.8) * 0.5)
        
        # Very high anger reduces valence (negativity bias)
        if anger > 0.9:
            state.valence *= (1.0 - (anger - 0.9) * 0.5)  # Scale down
    
    @staticmethod
    def apply_coherence_constraints(state) -> None:
        """
        Enforce emotional coherence (prevent contradictory states).
        
        Rules:
        - High tension + High vulnerability = impossible (too conflicted)
        - High arousal + Low valence = must be tense (anxiety)
        - Low tension + High arousal = must be positive (joy/excitement)
        
        Args:
            state: EmotionalState object to constrain (modified in-place)
        """
        # Impossible state: very high tension AND very high vulnerability
        # (can't be both maximally stressed AND maximally open)
        if state.tension > 0.8 and state.vulnerability > 0.8:
            state.vulnerability = 0.6  # Reduce openness
        
        # High arousal forces emotional direction
        if state.arousal > 0.7:
            # High arousal + negative valence → must be tense (anger/anxiety)
            if state.valence < 0.4:
                state.tension = min(1.0, state.tension + 0.2)
            # High arousal + positive valence → must be relaxed (joy)
            elif state.valence > 0.7:
                state.tension = max(0.0, state.tension - 0.1)
    
    @staticmethod
    def clamp_all_dimensions(state) -> None:
        """
        Clamp all emotional dimensions to valid range.
        
        Args:
            state: EmotionalState object to clamp (modified in-place)
        """
        state.valence = EmotionalGates.clamp_value(state.valence)
        state.arousal = EmotionalGates.clamp_value(state.arousal)
        state.tension = EmotionalGates.clamp_value(state.tension)
        state.vulnerability = EmotionalGates.clamp_value(state.vulnerability)
        state.anger_level = EmotionalGates.clamp_value(state.anger_level)
