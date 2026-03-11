"""
Emotional System Constants
Defines modes, thresholds, and emotional parameters.
"""

# Response modes
RESPONSE_MODES = {
    "NORMAL": "Standard conversational response",
    "SHORT": "Curt, minimal response",
    "COLD": "Single-word or very short response",
    "REFUSAL": "Refuses to engage (1-2 words max)",
    "SILENT": "No response at all",
}

# Anger thresholds (these map to response modes)
ANGER_THRESHOLDS = {
    "NORMAL": 0.0,      # anger_level < 1 → NORMAL
    "SHORT": 1.0,       # anger_level >= 1 → SHORT
    "COLD": 2.0,        # anger_level >= 2 → COLD
    "REFUSAL": 3.0,     # anger_level >= 3 → REFUSAL (one-time)
    "SILENT": 3.0,      # anger_level >= 3 → SILENT
}

# Emotional state dimensions
EMOTIONAL_DIMENSIONS = {
    "valence": {"min": 0.0, "max": 1.0, "baseline": 0.5, "description": "Positivity"},
    "arousal": {"min": 0.0, "max": 1.0, "baseline": 0.3, "description": "Energy level"},
    "tension": {"min": 0.0, "max": 1.0, "baseline": 0.2, "description": "Stress"},
    "vulnerability": {"min": 0.0, "max": 1.0, "baseline": 0.3, "description": "Openness"},
}

# Signal classifications
SIGNAL_POLARITIES = ["positive", "neutral", "negative"]
SIGNAL_INTENSITIES = ["low", "medium", "high"]
SIGNAL_RELATIONS = ["caring", "apologetic", "neutral", "dismissive", "hostile"]

# Anger dynamics
ANGER_CONFIG = {
    "hostile_streak_threshold": 2,      # consecutive hostile → escalate
    "calm_streak_threshold": 4,         # consecutive calm → decay
    "max_anger": 0.95,                  # cannot exceed
    "min_anger": 0.0,                   # cannot go below
    "increase_amount": 1.0,             # how much to increase
    "decay_amount": 0.5,                # how much to decrease
}

# Smoothing and decay parameters
ENGINE_PARAMS = {
    "alpha": 0.3,                       # smoothing factor
    "decay": 0.05,                      # base decay rate
    "anger_decay_bias": 0.5,            # how much anger affects decay
}

# Default signal (fallback when extraction fails)
FALLBACK_SIGNAL = {
    "polarity": "neutral",
    "intensity": "low",
    "relation": "neutral",
}

# Timeout values (seconds)
TIMEOUTS = {
    "signal_extraction": 30,
    "dialogue_generation": 30,
    "server_request": 60,
}

# Logging configuration
LOG_LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
DEFAULT_LOG_LEVEL = "INFO"
