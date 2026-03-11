"""Emotional state visualization using matplotlib."""

import logging
import matplotlib
matplotlib.use("TkAgg")

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


def infer_label(state) -> str:
    """
    Infer emotional label from state vector.
    Uses multi-dimensional emotional space mapping.
    
    Args:
        state: EmotionalState object with v, a, t, u dimensions
        
    Returns:
        Emotional label string
    """
    v = state.valence              # Positivity (-1 to 1)
    a = state.arousal              # Energy (0 to 1)
    t = state.tension              # Stress (0 to 1)
    u = state.vulnerability        # Openness (0 to 1)

    # Emotional quadrants
    if v > 0.5 and u > 0.5 and t < 0.2:
        return "Affection"
    if v > 0.4 and a > 0.4:
        return "Joy"
    if v < 0.4 and t > 0.5:  # Fixed: was comparing to -0.4 which is invalid
        return "Anger"
    if v < 0.4 and u > 0.5:
        return "Sadness"
    if a < 0.2 and t < 0.3:
        return "Calm"
    if t > 0.4 and a > 0.4:
        return "Stress"

    return "Neutral"


class EmotionVisualizer:
    """
    Real-time visualization of emotional state in 2D space.
    Maps 4D emotional state to 2D plot for visualization.
    """
    
    # Window size for label smoothing (number of frames)
    LABEL_WINDOW = 8
    # Animation update interval in milliseconds
    ANIMATION_INTERVAL = 200
    # Region of normal emotional space (circle radius)
    NORMAL_REGION_RADIUS = 0.6
    
    def __init__(self):
        """Initialize visualization."""
        try:
            self.fig, self.ax = plt.subplots(figsize=(6, 6))

            self.ax.set_xlim(-1, 1)
            self.ax.set_ylim(-1, 1)
            self.ax.axhline(0, linewidth=1)
            self.ax.axvline(0, linewidth=1)

            self.ax.set_xlabel("Arousal  →")
            self.ax.set_ylabel("Valence  ↑")

            # Axis labels explaining 4D mapping
            self.ax.text(0.02, -0.95, "Vulnerability ↓", fontsize=9)
            self.ax.text(-0.95, 0.02, "Tension ←", fontsize=9)

            # Circle showing normal emotional region
            self.region = plt.Circle(
                (0, 0), 
                self.NORMAL_REGION_RADIUS, 
                fill=False, 
                linewidth=2
            )
            self.ax.add_patch(self.region)

            # --- trajectory trace ---
            self.x_history: List[float] = []
            self.y_history: List[float] = []
            self.trace, = self.ax.plot([], [], color="red", alpha=0.8, linewidth=3)

            # --- current point ---
            self.point, = self.ax.plot([], [], "ro", markersize=8)

            # --- label smoothing (mode voting) ---
            self.label_history: List[str] = []

            # Status text display
            self.text = self.ax.text(
                -0.95, 0.9, "", fontsize=10, verticalalignment="top"
            )

            self.state = None

            # Animated update
            self.anim = FuncAnimation(
                self.fig,
                self._animate,
                interval=self.ANIMATION_INTERVAL,
                cache_frame_data=False
            )
        except Exception as e:
            logger.error(f"Failed to initialize visualizer: {e}")
            raise

    def update_state(self, state: Any) -> None:
        """
        Update the state to display.
        
        Args:
            state: EmotionalState object
        """
        if state is not None:
            self.state = state

    def reset_trail(self) -> None:
        """Clear visualization history."""
        self.x_history.clear()
        self.y_history.clear()
        self.label_history.clear()
        logger.debug("Reset visualization trail")

    def _animate(self, frame_num: int) -> tuple:
        """
        Animation frame update.
        
        Args:
            frame_num: Current frame number (unused but required by FuncAnimation)
            
        Returns:
            Tuple of updated artists
        """
        if not self.state:
            return self.point, self.trace

        try:
            # --- Map 4D state to 2D plot ---
            # X-axis: Arousal (energy) vs Tension (stress)
            x = self.state.arousal - self.state.tension
            
            # Y-axis: Valence (positivity) vs Vulnerability (defensiveness)
            y = self.state.valence - self.state.vulnerability

            self.x_history.append(x)
            self.y_history.append(y)

            # Update point position
            self.point.set_data([x], [y])
            # Update trace line
            self.trace.set_data(self.x_history, self.y_history)

            # --- Stabilized label (mode voting over window) ---
            raw = infer_label(self.state)
            self.label_history.append(raw)

            # Keep only recent labels
            self.label_history = self.label_history[-self.LABEL_WINDOW:]
            
            # Use most common label in window
            label = max(set(self.label_history), key=self.label_history.count)

            # Update text display
            self.text.set_text(
                f"Emotion: {label}\n"
                f"Valence: {self.state.valence:.2f}\n"
                f"Arousal: {self.state.arousal:.2f}\n"
                f"Vulnerability: {self.state.vulnerability:.2f}\n"
                f"Tension: {self.state.tension:.2f}"
            )

            return self.point, self.trace
            
        except Exception as e:
            logger.error(f"Error in animation frame: {e}")
            return self.point, self.trace

    def start(self) -> None:
        """
        Start the interactive visualization.
        Blocks until window is closed.
        """
        try:
            plt.show()
        except Exception as e:
            logger.error(f"Error in visualization: {e}")
