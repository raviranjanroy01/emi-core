import matplotlib
matplotlib.use("TkAgg")

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation


def infer_label(state):
    v = state.valence
    a = state.arousal
    t = state.tension
    u = state.vulnerability

    if v > 0.5 and u > 0.5 and t < 0.2:
        return "Affection"
    if v > 0.4 and a > 0.4:
        return "Joy"
    if v < -0.4 and t > 0.5:
        return "Anger"
    if v < -0.4 and u > 0.5:
        return "Sadness"
    if a < 0.2 and t < 0.3:
        return "Calm"
    if t > 0.4 and a > 0.4:
        return "Stress"

    return "Neutral"


class EmotionVisualizer:
    def __init__(self):
        self.fig, self.ax = plt.subplots(figsize=(6, 6))

        self.ax.set_xlim(-1, 1)
        self.ax.set_ylim(-1, 1)
        self.ax.axhline(0, linewidth=1)
        self.ax.axvline(0, linewidth=1)

        self.ax.set_xlabel("Arousal  →")
        self.ax.set_ylabel("Valence  ↑")

        self.ax.text(0.02, -0.95, "Vulnerability ↓", fontsize=9)
        self.ax.text(-0.95, 0.02, "Tension ←", fontsize=9)

        self.region = plt.Circle((0, 0), 0.6, fill=False, linewidth=2)
        self.ax.add_patch(self.region)

        # --- trajectory ---
        self.x_history = []
        self.y_history = []
        self.trace, = self.ax.plot([], [], color="red", alpha=0.8, linewidth=3)

        # --- current point ---
        self.point, = self.ax.plot([], [], "ro", markersize=8)

        # --- label smoothing ---
        self.label_history = []

        self.text = self.ax.text(
            -0.95, 0.9, "", fontsize=10, verticalalignment="top"
        )

        self.state = None

        self.anim = FuncAnimation(
            self.fig,
            self._animate,
            interval=200,
            cache_frame_data=False
        )

    def update_state(self, state):
        self.state = state

    def reset_trail(self):
        self.x_history.clear()
        self.y_history.clear()
        self.label_history.clear()

    def _animate(self, _):
        if not self.state:
            return self.point, self.trace

        # --- map to 2D ---
        x = self.state.arousal - self.state.tension
        y = self.state.valence - self.state.vulnerability

        self.x_history.append(x)
        self.y_history.append(y)

        self.point.set_data([x], [y])
        self.trace.set_data(self.x_history, self.y_history)

        # --- stabilized label ---
        raw = infer_label(self.state)
        self.label_history.append(raw)

        WINDOW = 8
        self.label_history = self.label_history[-WINDOW:]
        label = max(set(self.label_history), key=self.label_history.count)

        self.text.set_text(
            f"Emotion: {label}\n"
            f"Valence: {self.state.valence:.2f}\n"
            f"Arousal: {self.state.arousal:.2f}\n"
            f"Vulnerability: {self.state.vulnerability:.2f}\n"
            f"Tension: {self.state.tension:.2f}"
        )

        return self.point, self.trace

    def start(self):
        plt.show()