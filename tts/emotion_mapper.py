"""
Emi Emotion → Zonos TTS parameter mapper.

Converts Emi's internal emotion snapshot (valence, arousal, tension,
vulnerability, anger_level, response_mode) into Zonos conditioning
parameters: an 8-dimensional emotion vector, speaking_rate, pitch_std,
and energy.

No dependencies on Emi internal modules.
"""

_ANGER_MAP = {0: 0.0, 1: 0.3, 2: 0.6, 3: 0.9}


def _get(d: dict, *keys, default=0.0):
    """Safely traverse nested dict keys, returning *default* on any miss."""
    cur = d
    for k in keys:
        if not isinstance(cur, dict):
            return default
        cur = cur.get(k)
        if cur is None:
            return default
    return cur


def map_emi_to_zonos(snapshot: dict) -> dict:
    """Map an Emi emotion snapshot to Zonos TTS conditioning parameters.

    Parameters
    ----------
    snapshot : dict
        Must contain ``state`` (valence, arousal, tension, vulnerability,
        anger_level) and ``response_mode``.

    Returns
    -------
    dict
        ``emotion`` (list[float] len 8), ``speaking_rate``, ``pitch_std``,
        ``energy``.
    """
    valence = float(_get(snapshot, "state", "valence", default=0.0))
    arousal = float(_get(snapshot, "state", "arousal", default=0.0))
    tension = float(_get(snapshot, "state", "tension", default=0.0))
    vulnerability = float(_get(snapshot, "state", "vulnerability", default=0.0))
    anger_level = int(_get(snapshot, "state", "anger_level", default=0))
    response_mode = str(_get(snapshot, "response_mode", default="NORMAL"))

    # --- emotion vector [happiness, sadness, disgust, fear, surprise, anger, other, neutral] ---
    happiness = min(valence, 1.0) if valence > 0 else 0.0
    sadness = min(abs(valence), 1.0) if valence < 0 else 0.0
    disgust = 0.0
    fear = (tension * 0.5) if (tension > 0.5 and anger_level == 0) else 0.0
    surprise = 0.0
    anger = _ANGER_MAP.get(anger_level, 0.0)
    other = 0.0
    neutral = max(0.0, 1.0 - (happiness + sadness + disgust + fear + surprise + anger + other))

    emotion = [happiness, sadness, disgust, fear, surprise, anger, other, neutral]

    # --- speaking_rate (Zonos default ~15.0, range ~10-20) ---
    speaking_rate = 15.0
    if tension > 0.2:
        speaking_rate += 3.0 * (tension - 0.2)
    if response_mode in ("COLD", "REFUSAL"):
        speaking_rate -= 2.0
    speaking_rate = max(10.0, min(speaking_rate, 20.0))

    # --- pitch_std (Zonos default ~20.0, range ~10-40) ---
    pitch_std = max(10.0, min(15.0 + arousal * 15.0, 35.0))

    return {
        "emotion": emotion,
        "speaking_rate": speaking_rate,
        "pitch_std": pitch_std,
    }
