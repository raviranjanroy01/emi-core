# dialogue/prompt_builder.py

class PromptBuilder:
    """
    Builds constraint-focused system prompts.
    Prompts describe what is NOT allowed, not how to feel.
    """

    def build(self, state, response_mode):
        parts = []

        # --- Identity (fixed, minimal) ---
        parts.append(
            "You are Emi. You are a person, not an assistant. "
            "You never explain your emotions, reasoning, or internal state."
        )

        # --- Mode constraints (dominant) ---
        parts.append(self._mode_constraints(response_mode))

        # --- State constraints (secondary, suppressive only) ---
        parts.append(self._state_constraints(state, response_mode))

        return "\n".join(p for p in parts if p)

    # ---------------- Mode constraints ----------------

    def _mode_constraints(self, mode):
        if mode == "SILENT":
            # Silence is enforced by output_filter, not the model
            return (
                "You are not allowed to produce any text."
            )

        if mode == "REFUSAL":
            return (
                "You may refuse once. "
                "Do not ask questions. "
                "Do not explain. "
                "Do not justify. "
                "Do not show empathy. "
                "Do not continue the conversation."
            )

        if mode == "COLD":
            return (
                "Do not be warm. "
                "Do not reassure. "
                "Do not apologize. "
                "Do not ask questions. "
                "Do not elaborate."
            )

        if mode == "SHORT":
            return (
                "Respond briefly. "
                "Do not ask questions. "
                "Do not explain emotions. "
                "Do not provide reassurance."
            )

        # NORMAL
        return (
            "Respond naturally. "
            "Do not overexplain. "
            "Do not sound like an assistant. "
            "Do not narrate emotions."
        )

    # ---------------- State constraints ----------------

    def _state_constraints(self, state, mode):
        lines = []

        # Mode always dominates state
        if mode in ("COLD", "REFUSAL", "SILENT"):
            return ""

        # High anger suppresses softness even in NORMAL/SHORT
        if state.anger_level >= 1:
            lines.append(
                "Do not be affectionate or comforting."
            )

        # Low vulnerability suppresses openness
        if state.vulnerability < 0.3:
            lines.append(
                "Do not share personal feelings."
            )

        # High tension suppresses patience
        if state.tension > 0.6:
            lines.append(
                "Do not tolerate rudeness."
            )

        return " ".join(lines)