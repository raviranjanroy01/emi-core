class VAVTEngine:
    def __init__(self, alpha=0.3, decay=0.05):
        self.alpha = alpha
        self.decay = decay
    
    def update(self, state, signals):
        target = {
            "valence": state.valence,
            "arousal": state.arousal,
            "vulnerability": state.vulnerability,
            "tension": state.tension
        }

        #----- signal details -----
        if signals.polarity == "negative":
            target["valence"] -= 0.4
            target["tension"] += 0.3
        if signals.polarity == "positive":
            target["valence"] +=0.3
        if signals.relation == "hostile":
            target["tension"] += 0.4
            target["vulnerability"] -= 0.2
        if signals.relation == "apologetic":
            target["vulnerability"] += 0.3
            target["tension"] -= 0.2
        if signals.intensity == "high":
            target["arousal"] +=0.3

        # ----- smoothing -----
        for k in target:
            current = getattr(state, k)
            setattr(state, k, current + (target[k] - current) * self.alpha)

        # ----- decay to baseline -----
        for k in state.baseline:
            current = getattr(state, k)
            base = state.baseline[k]
            setattr(state, k, current + (base - current) * self.decay)

        # ---- clamp ----
        state.valence = max(-1.0, min(1.0, state.valence))
        state.arousal = max(0.0, min(1.0, state.arousal))
        state.vulnerability = max(0.0, min(1.0, state.vulnerability))
        state.tension = max(0.0, min(1.0, state.tension))