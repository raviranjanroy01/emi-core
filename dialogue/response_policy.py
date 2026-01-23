class ResponsePolicy:
    """
    Determines how Emi is allowed to respond,
    based purely on emotional state.
    """
    def __init__(self):
        self.last_mode = "NORMAL"
        self.calm_steps = 0
        self.refusal_used = False
    
    def reset(self):
        self.last_mode = "NORMAL"
        self.calm_steps = 0
        self.refusal_used = False

    def decide(self, state):
        anger = state.anger_level
        tension = state.tension

        # ------ Esclation (fast) -----
        if anger >= 3:
            if self.refusal_used:
                mode = "SILENT"
            else:
                self.refusal_used = True
                mode = "REFUSAL"
        elif anger == 2:
            mode ="COLD"
        
        elif anger == 1:
            mode = "SHORT"

        else:
            mode = "NORMAL"

        # ----- De-esclation (slow, gated) -----

        if mode == "NORMAL":
            if self.last_mode in ("SHORT", "COLD"):
                self.calm_steps += 1
                if self.calm_steps < 2:
                    mode = self.last_mode
            else:
                self.calm_steps = 0
        else:
            self.calm_steps = 0

        # ----- Silence dominance -----
        if self.last_mode =="SILENT" and mode != "NORMAL":
            mode = "SILENT"
        
        # ----- Reset refusal only after full calm -----
        if anger == 0 and mode == "NORMAL":
            self.refusal_used = False
        
        self.last_mode = mode
        return mode