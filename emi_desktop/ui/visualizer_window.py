"""
Real-time emotional state visualizer — Qt-native with embedded matplotlib.

Shows:
  - 2D emotional trajectory (arousal−tension vs valence−vulnerability)
  - Live bar gauges for all 5 state dimensions
  - Current relationship stage, hidden emotion, defense, response mode
  - Emotion label (inferred from state vector)

Opens as a non-blocking Qt window alongside the desktop avatar.
"""

import logging
from typing import List, Dict, Any, Optional

import matplotlib
matplotlib.use("QtAgg")  # Qt-compatible backend

import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCore import Qt, QTimer

logger = logging.getLogger(__name__)

# ── Emotion label inference ──────────────────────────────────────────

def _infer_label(state: Dict[str, float]) -> str:
    """Infer a human-readable emotion label from the 5D state."""
    v = state.get("valence", 0.0)
    a = state.get("arousal", 0.2)
    t = state.get("tension", 0.2)
    u = state.get("vulnerability", 0.3)
    anger = state.get("anger_level", 0)

    if anger >= 3:
        return "Rage"
    if anger >= 2:
        return "Anger"
    if v > 0.5 and u > 0.5 and t < 0.2:
        return "Affection"
    if v > 0.4 and a > 0.4:
        return "Joy"
    if t > 0.5 and v < 0.1:
        return "Anger"
    if v < -0.1 and u > 0.5:
        return "Sadness"
    if a < 0.15 and t < 0.25:
        return "Calm"
    if t > 0.4 and a > 0.4:
        return "Stress"
    if v > 0.2:
        return "Pleased"
    if v < -0.1:
        return "Irritated"
    return "Neutral"


# ── Visualizer Widget ────────────────────────────────────────────────

class VisualizerWindow(QWidget):
    """Non-blocking Qt window with embedded matplotlib canvas."""

    # How many trajectory points to keep
    MAX_TRAIL = 60

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Emi — Emotional State Visualizer")
        self.setMinimumSize(720, 520)
        self.resize(780, 560)
        self.setWindowFlags(Qt.Window)

        # ── Data buffers ──
        self._x_trail: List[float] = []
        self._y_trail: List[float] = []
        self._label_history: List[str] = []
        self._last_snapshot: Optional[Dict[str, Any]] = None

        # ── Build matplotlib figure with 2 subplots ──
        self._fig = Figure(figsize=(8, 5), dpi=100, facecolor="#1e1e1e")
        self._canvas = FigureCanvas(self._fig)

        # Left: 2D trajectory plot
        self._ax_traj = self._fig.add_subplot(121)
        # Right: bar gauges
        self._ax_bars = self._fig.add_subplot(122)

        self._setup_trajectory_ax()
        self._setup_bars_ax()
        self._fig.tight_layout(pad=2.0)

        # ── Layout ──
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._canvas)

        # ── Refresh timer (redraws the canvas) ──
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._redraw)
        self._timer.start(300)  # ms

    # ── Axis setup ───────────────────────────────────────────────────

    def _setup_trajectory_ax(self):
        ax = self._ax_traj
        ax.set_facecolor("#252525")
        ax.set_xlim(-1.1, 1.1)
        ax.set_ylim(-1.1, 1.1)
        ax.axhline(0, color="#555", linewidth=0.5)
        ax.axvline(0, color="#555", linewidth=0.5)
        ax.set_xlabel("Arousal − Tension →", color="#aaa", fontsize=9)
        ax.set_ylabel("Valence − Vulnerability ↑", color="#aaa", fontsize=9)
        ax.set_title("Emotional Trajectory", color="#ddd", fontsize=10)
        ax.tick_params(colors="#888", labelsize=8)
        for spine in ax.spines.values():
            spine.set_color("#444")

        # Normal-region circle
        circle = plt.Circle((0, 0), 0.6, fill=False, linewidth=1.5,
                            edgecolor="#666", linestyle="--")
        ax.add_patch(circle)

        # Persistent artists
        self._trail_line, = ax.plot([], [], color="#ff6b6b", alpha=0.7,
                                    linewidth=2)
        self._dot, = ax.plot([], [], "o", color="#ff3333", markersize=9,
                             zorder=5)
        self._label_text = ax.text(-1.05, 1.0, "", color="#eee", fontsize=10,
                                   verticalalignment="top", fontweight="bold")

    def _setup_bars_ax(self):
        ax = self._ax_bars
        ax.set_facecolor("#252525")
        ax.set_title("State Dimensions", color="#ddd", fontsize=10)
        ax.tick_params(colors="#888", labelsize=8)
        for spine in ax.spines.values():
            spine.set_color("#444")

        # We'll redraw bars each frame, but set up the static axis
        ax.set_xlim(0, 1.05)
        ax.set_ylim(-0.5, 7.5)
        ax.invert_yaxis()

    # ── Public API ───────────────────────────────────────────────────

    def feed_snapshot(self, snapshot: Optional[Dict[str, Any]]):
        """Called after each Emi reply with the full runtime snapshot."""
        if snapshot and isinstance(snapshot, dict):
            self._last_snapshot = snapshot

    # ── Redraw ───────────────────────────────────────────────────────

    def _redraw(self):
        """Periodic canvas redraw driven by QTimer."""
        snap = self._last_snapshot
        if snap is None:
            return

        state = snap.get("state", {})
        if not isinstance(state, dict):
            return

        # Extract dimensions
        v = float(state.get("valence", 0))
        a = float(state.get("arousal", 0.2))
        t = float(state.get("tension", 0.2))
        u = float(state.get("vulnerability", 0.3))
        anger = float(state.get("anger_level", 0))

        # 2D mapping
        x = a - t
        y = v - u

        # Trail
        self._x_trail.append(x)
        self._y_trail.append(y)
        if len(self._x_trail) > self.MAX_TRAIL:
            self._x_trail = self._x_trail[-self.MAX_TRAIL:]
            self._y_trail = self._y_trail[-self.MAX_TRAIL:]

        # Update trajectory artists
        self._trail_line.set_data(self._x_trail, self._y_trail)
        self._dot.set_data([x], [y])

        # Smoothed label (mode of last 6)
        raw_label = _infer_label(state)
        self._label_history.append(raw_label)
        self._label_history = self._label_history[-6:]
        label = max(set(self._label_history), key=self._label_history.count)

        # Meta info
        rel = snap.get("relationship", {})
        hidden = snap.get("hidden_emotion", {})
        defense = snap.get("defense", {})
        mode = snap.get("response_mode", "?")

        stage_name = rel.get("stage_name", "?") if isinstance(rel, dict) else "?"
        trust = rel.get("trust", 0) if isinstance(rel, dict) else 0
        hidden_emo = hidden.get("current_hidden", "?") if isinstance(hidden, dict) else "?"
        defense_name = defense.get("active_defense", "none") if isinstance(defense, dict) else "none"

        self._label_text.set_text(
            f"Emotion: {label}\n"
            f"Mode: {mode}\n"
            f"Stage: {stage_name}\n"
            f"Hidden: {hidden_emo}\n"
            f"Defense: {defense_name}"
        )

        # Redraw bar chart
        ax = self._ax_bars
        ax.clear()
        ax.set_facecolor("#252525")
        ax.set_title("State Dimensions", color="#ddd", fontsize=10)
        ax.tick_params(colors="#888", labelsize=8)
        for spine in ax.spines.values():
            spine.set_color("#444")
        ax.set_xlim(0, 1.05)

        dims = [
            ("Valence",       max(0, v),        "#4ecdc4"),
            ("Arousal",       a,                "#ffe66d"),
            ("Tension",       t,                "#ff6b6b"),
            ("Vulnerability", u,                "#c9b1ff"),
            ("Anger",         anger / 3.0,      "#ff3333"),
            ("Trust",         float(trust),      "#6bff8e"),
        ]

        labels = [d[0] for d in dims]
        vals = [d[1] for d in dims]
        colors = [d[2] for d in dims]

        y_pos = range(len(dims))
        bars = ax.barh(y_pos, vals, color=colors, height=0.6, edgecolor="#444")
        ax.set_yticks(list(y_pos))
        ax.set_yticklabels(labels, color="#ccc", fontsize=9)
        ax.invert_yaxis()

        # Value labels on bars
        for bar, val in zip(bars, vals):
            ax.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height() / 2,
                    f"{val:.2f}", va="center", color="#ddd", fontsize=8)

        self._fig.tight_layout(pad=2.0)
        self._canvas.draw_idle()
