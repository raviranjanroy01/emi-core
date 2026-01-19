class ResponsePolicy:
    """
    Determines how Emi is allowed to respond,
    based purely on emotional state.
    """

    def decide(self, state):
        """
        Returns one of:
        NORMAL, SHORT, COLD, REFUSAL, SILENT
        """

        # --- Absolute refusal ---
        if state.anger_level >= 3:
            if state.tension > 0.7:
                return "SILENT"
            return "REFUSAL"

        # --- Cold distancing ---
        if state.anger_level == 2:
            if state.vulnerability < 0.2:
                return "COLD"
            return "SHORT"

        # --- Hurt but open ---
        if state.anger_level == 1:
            if state.tension > 0.4:
                return "SHORT"
            return "NORMAL"

        # --- No anger ---
        if state.vulnerability < 0.2 and state.tension > 0.3:
            return "SHORT"

        return "NORMAL"