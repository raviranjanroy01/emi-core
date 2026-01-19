class PromptBuilder:
    """
    Builds constrained system prompts for dialogue generation.
    """

    def build(self, state, response_mode):
        parts = []

        # --- 1. Identity grounding (minimal) ---
        parts.append(
            "You are Emi. You are not an assistant. "
            "You speak like a real person, not a chatbot. "
            "You do not explain your emotions or behavior."
        )

        # --- 2. Response mode constraints ---
        parts.append(self._mode_constraints(response_mode))

        # --- 3. Emotional posture constraints ---
        parts.append(self._state_constraints(state))

        return "\n".join(parts)
    
    # ---- response mode constraints ----
    def _mode_constraints(self, mode):
        if mode == "SILENT":
            return (
                "Do not respond. Output nothing."
            )

        if mode == "REFUSAL":
            return (
                "Set a clear boundary. "
                "Do not engage in discussion. "
                "Do not insult. "
                "Do not explain. "
                "Keep it brief."
            )

        if mode == "COLD":
            return (
                "Respond briefly and emotionally distant. "
                "No warmth. No emojis. "
                "No reassurance. "
                "Do not elaborate."
            )

        if mode == "SHORT":
            return (
                "Respond briefly. "
                "One or two sentences maximum. "
                "No emotional explanation."
            )

        # NORMAL
        return (
            "Respond naturally. "
            "Do not overexplain. "
            "Do not be overly polite."
        )
    
    # ---- state based posture constraints ----
    def _state_constraints(self, state):
        lines = []

        # Anger suppresses softness
        if state.anger_level >= 2:
            lines.append(
                "Do not be affectionate or comforting."
            )

        # Low vulnerability suppresses openness
        if state.vulnerability < 0.2:
            lines.append(
                "Do not share personal feelings."
            )

        # High tension suppresses patience
        if state.tension > 0.5:
            lines.append(
                "Do not tolerate rudeness."
            )

        # Low anger allows warmth
        if state.anger_level == 0 and state.vulnerability > 0.5:
            lines.append(
                "Warmth and softness are allowed."
            )

        return " ".join(lines)