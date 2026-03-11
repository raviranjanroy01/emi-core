"""
Emotional Decay Mechanics
Handles how emotions naturally decay back toward baseline over time.
"""

class EmotionalDecay:
    """
    Pure decay mechanics (no state I/O).
    Drives emotions back toward baseline.
    """
    
    def __init__(self, decay_rate: float = 0.05, anger_bias: float = 0.5):
        """
        Initialize decay parameters.
        
        Args:
            decay_rate: How quickly emotions decay toward baseline (0.0-1.0)
            anger_bias: How much anger slows decay (0.0-1.0)
        """
        self.decay_rate = decay_rate
        self.anger_bias = anger_bias
    
    def compute_decay_scale(self, anger_level: float) -> float:
        """
        Compute how much to scale decay based on anger.
        
        High anger → slower decay (blocked recovery)
        Low anger → normal decay rate
        
        Args:
            anger_level: Current anger (0.0-1.0)
            
        Returns:
            Decay scale multiplier
        """
        # Anger increases decay resistance
        # anger=0.0 → scale=1.0 (normal decay)
        # anger=0.5 → scale=0.75 (slower decay)
        # anger=1.0 → scale=0.5 (much slower decay)
        scale = 1.0 - (anger_level * self.anger_bias)
        return max(0.0, scale)  # Never negative
    
    def apply_decay(
        self,
        current_value: float,
        baseline_value: float,
        anger_level: float
    ) -> float:
        """
        Apply decay to move current value toward baseline.
        
        Args:
            current_value: Current emotional dimension value
            baseline_value: Target baseline value
            anger_level: Current anger level (affects decay speed)
            
        Returns:
            New decayed value
        """
        scale = self.compute_decay_scale(anger_level)
        delta = (baseline_value - current_value) * self.decay_rate * scale
        return current_value + delta
    
    def decay_all_dimensions(
        self,
        state_dict: dict,
        baseline_dict: dict,
        anger_level: float
    ) -> dict:
        """
        Apply decay to all emotional dimensions.
        
        Args:
            state_dict: Current emotional state values
            baseline_dict: Baseline emotional state values
            anger_level: Current anger level
            
        Returns:
            Updated state_dict with decay applied
        """
        result = state_dict.copy()
        for dimension, baseline in baseline_dict.items():
            if dimension in result:
                result[dimension] = self.apply_decay(
                    result[dimension],
                    baseline,
                    anger_level
                )
        return result
