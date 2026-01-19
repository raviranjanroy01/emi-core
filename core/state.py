class EmotionalState:
    """
    core emotional state.
    this class holds ONLY emotional truth.
    """
    def __init__(self):
        self.valence = 0.0 # [-1.0, +1.0]
        self.arousal = 0.2 # [0.0, 1.0]
        self.tension = 0.2 # [0.0, 1.0]
        self.vulnerability = 0.3 # [0.0, 1.0]

        # meta state
        self.anger_level = 0 # {0, 1, 2, 3}

        # baseline (home_state)
        self.baseline = {
            "valence": 0.0,
            "arousal": 0.2,
            "tension": 0.2,
            "vulnerability": 0.3
        }

    def anger_bias(self):
        """
        returns bias constraints imposed by anger level.
        these are caps/floors applied during decay & recovery.
        """

        if self.anger_level == 0:
            return {
                "vulnerability_max": 1.0,
                "tension_min": 0.0,
                "valence_max": 1.0,
                "decay_scale": 1.0
            }
        if self.anger_level == 1:
            return {
                "vulnerability_max": 0.6,
                "tension_min": 0.25,
                "valence_max": 0.4,
                "decay_scale": 0.7
            }
        if self.anger_level == 2:
            return {
                "vulnerability_max": 0.35,
                "tension_min": 0.45,
                "valence_max": 0.15,
                "decay_scale": 0.4
            }
        # if self.anger_level == 3:
        return {
            "vulnerability_max": 0.15,
            "tension_min": 0.65,
            "valence_max": -0.05,
            "decay_scale": 0.2
        }  

    def clamp(self):
        self.valence = max(-1.0, min(1.0, self.valence))
        self.arousal = max(0.0, min(1.0, self.arousal))
        self.tension = max(0.0, min(1.0, self.tension))
        self.vulnerability = max(0.0, min(1.0, self.vulnerability))
        self.anger_level = max(0, min(3, self.anger_level))

    def apply_anger_constraints(self):
        bias = self.anger_bias()

        # Cap vulnerability (can't open up when angry)
        self.vulnerability = min(self.vulnerability, bias["vulnerability_max"])

        # Floor tension (can't fully relax when angry)
        self.tension = max(self.tension, bias["tension_min"])

        # Cap positive valence (can't feel "good")
        self.valence = min(self.valence, bias["valence_max"])

        self.clamp()

    def increase_anger(self, amount=1):
        """
        Increase anger due to sustained hostility.
        This should be called by the engine, not perception.
        """
        self.anger_level = min(3, self.anger_level + amount)

    def decay_anger(self):
        """
        Anger decays ONLY under calm conditions.
        The engine decides when this is allowed.
        """
        if self.anger_level > 0:
            self.anger_level -= 1

