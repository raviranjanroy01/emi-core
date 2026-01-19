import matplotlib.pyplot as plt

class DiagnosticVisualizer:
    def __init__(self, history):
        self.history = history

    def show(self):
        steps = [s["step"] for s in self.history]

        valence = [s["state"]["valence"] for s in self.history]
        arousal = [s["state"]["arousal"] for s in self.history]
        tension = [s["state"]["tension"] for s in self.history]
        vulnerability = [s["state"]["vulnerability"] for s in self.history]
        anger = [s["state"]["anger_level"] for s in self.history]

        # Phase-space
        x = [s["state"]["arousal"] - s["state"]["tension"] for s in self.history]
        y = [s["state"]["valence"] - s["state"]["vulnerability"] for s in self.history]

        modes = [s["response_mode"] for s in self.history]

        fig, axs = plt.subplots(3, 1, figsize=(8, 8))

        # --- Panel 1: Phase space ---
        axs[0].plot(x, y, "-o")
        axs[0].set_title("Emotional Phase Space")
        axs[0].set_xlabel("Arousal - Tension")
        axs[0].set_ylabel("Valence - Vulnerability")

        # --- Panel 2: Time series ---
        axs[1].plot(steps, valence, label="Valence")
        axs[1].plot(steps, arousal, label="Arousal")
        axs[1].plot(steps, tension, label="Tension")
        axs[1].plot(steps, vulnerability, label="Vulnerability")
        axs[1].step(steps, anger, label="Anger", where="post")
        axs[1].legend()
        axs[1].set_title("Emotional State Over Time")

        # --- Panel 3: Response mode ---
        axs[2].plot(steps, modes, "o")
        axs[2].set_title("Response Mode Timeline")
        axs[2].set_xlabel("Step")

        plt.tight_layout()
        plt.show()