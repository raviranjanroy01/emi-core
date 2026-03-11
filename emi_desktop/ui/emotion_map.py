"""
Mapping from emotional state snapshot to UI sprite/mood.

Uses the full emotional pipeline data — hidden emotions, defense
mechanisms, state dimensions (valence, tension, vulnerability, anger),
response mode, and relationship stage — to pick the avatar sprite
that best reflects Emi's current internal state.

Available sprites:
    idle, happy, thinking, angry, sad (crying), sleeping
"""

from typing import Optional, Dict, Any


def _safe_float(val, default: float = 0.0) -> float:
    """Extract a numeric value, defaulting on bad data."""
    if isinstance(val, (int, float)):
        return float(val)
    return default


def _safe_str(val, default: str = "") -> str:
    if isinstance(val, str):
        return val.lower()
    return default


def map_ui_mood(snapshot: Optional[Dict[str, Any]]) -> str:
    """
    Map the full runtime snapshot to one of the 6 sprite keys.

    Priority order (highest → lowest):
        1. SILENT mode / withdrawal defense         → sleeping
        2. REFUSAL mode                              → angry
        3. High anger (≥ 2) or irritation defense    → angry
        4. COLD mode + anger ≥ 1                     → angry
        5. Hidden = hurt  + high vulnerability       → sad
        6. Hidden = lonely                           → sad
        7. Hidden = guilty + notable vulnerability   → sad
        8. High tension (> 0.55) + low valence       → angry
        9. Hidden = fond / protective                → happy
       10. Positive valence (> 0.25)                 → happy
       11. Stage ≥ 3 + caring signal                 → happy
       12. SHORT mode                                → thinking
       13. default                                   → idle

    Args:
        snapshot: Emotional state snapshot from EmiRuntime.process_input().

    Returns:
        One of: "idle", "happy", "thinking", "angry", "sad", "sleeping"
    """
    if snapshot is None or not isinstance(snapshot, dict):
        return "idle"

    # ---- Extract sub-dicts safely ----
    response_mode = _safe_str(snapshot.get("response_mode"), "normal")
    state = snapshot.get("state") if isinstance(snapshot.get("state"), dict) else {}
    relationship = snapshot.get("relationship") if isinstance(snapshot.get("relationship"), dict) else {}
    hidden_info = snapshot.get("hidden_emotion") if isinstance(snapshot.get("hidden_emotion"), dict) else {}
    defense_info = snapshot.get("defense") if isinstance(snapshot.get("defense"), dict) else {}
    signals = snapshot.get("signals") if isinstance(snapshot.get("signals"), dict) else {}

    # ---- Extract individual values ----
    anger = _safe_float(state.get("anger_level"))
    valence = _safe_float(state.get("valence"))
    tension = _safe_float(state.get("tension"))
    vulnerability = _safe_float(state.get("vulnerability"))

    rel_stage = int(_safe_float(relationship.get("stage"), 1))
    hidden = _safe_str(hidden_info.get("current_hidden"), "neutral")
    defense = _safe_str(defense_info.get("active_defense"), "none")
    relation_signal = _safe_str(signals.get("relation"), "neutral")

    # ========== Priority-based sprite selection ==========

    # 1. Silent / withdrawal  →  sleeping
    if response_mode == "silent" or defense == "withdrawal":
        return "sleeping"

    # 2. Refusal  →  angry
    if response_mode == "refusal":
        return "angry"

    # 3. High anger or irritation defense  →  angry
    if anger >= 2 or defense == "irritation":
        return "angry"

    # 4. Cold + notable anger  →  angry
    if response_mode == "cold" and anger >= 1:
        return "angry"

    # 5. Hurt + vulnerable  →  sad
    if hidden == "hurt" and vulnerability > 0.45:
        return "sad"

    # 6. Lonely  →  sad
    if hidden == "lonely":
        return "sad"

    # 7. Guilty + vulnerable  →  sad
    if hidden == "guilty" and vulnerability > 0.35:
        return "sad"

    # 8. High tension + negative valence  →  angry
    if tension > 0.55 and valence < 0.0:
        return "angry"

    # 9. Fond / protective (hidden warmth leaking)  →  happy
    if hidden in ("fond", "protective"):
        return "happy"

    # 10. Positive valence  →  happy
    if valence > 0.25:
        return "happy"

    # 11. Higher relationship stage + caring input  →  happy
    if rel_stage >= 3 and relation_signal == "caring":
        return "happy"

    # 12. Cold mode (low anger) — she's annoyed but controlled
    if response_mode == "cold":
        return "angry"

    # 13. Short mode  →  thinking
    if response_mode == "short":
        return "thinking"

    # 14. Default
    return "idle"
