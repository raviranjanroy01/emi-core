def map_ui_mood(snapshot: dict) -> str:
    """
    Map core snapshot to UI sprite key.
    This is UI-only logic.
    """
    if not snapshot:
        return "idle"

    mode = snapshot.get("response_mode")
    anger = snapshot.get("state", {}).get("anger_level", 0)

    if mode == "SILENT":
        return "sleeping"
    if mode in ("REFUSAL", "COLD") and anger >= 1:
        return "angry"
    if mode == "SHORT":
        return "thinking"
    if mode == "NORMAL" and anger == 0:
        return "idle"

    return "idle"