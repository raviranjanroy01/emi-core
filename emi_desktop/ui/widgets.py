"""
Custom PyQt6 widgets for Emi Desktop interface.
"""

from PySide6.QtWidgets import QWidget, QLabel, QFrame, QHBoxLayout
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QColor


class EmotionalStateWidget(QWidget):
    """
    Displays current emotional state as colored bars.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.state = {}
        self.init_ui()
    
    def init_ui(self):
        pass  # Placeholder for UI initialization
    
    def update_state(self, state_dict: dict):
        """
        Update displayed emotional state.
        
        Args:
            state_dict: Dictionary with valence, arousal, tension, vulnerability, anger_level
        """
        self.state = state_dict
        self.update()  # Trigger repaint


class MoodIndicator(QFrame):
    """
    Small indicator showing current mood/response mode.
    """
    
    MOOD_COLORS = {
        "NORMAL": QColor(100, 200, 100),      # Green
        "SHORT": QColor(200, 200, 100),       # Yellow
        "COLD": QColor(100, 150, 200),        # Blue
        "REFUSAL": QColor(200, 100, 100),     # Red
        "SILENT": QColor(80, 80, 80),         # Gray
    }
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_mode = "NORMAL"
        self.init_ui()
    
    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 2, 6, 2)
        self.setFrameStyle(QFrame.NoFrame)
        self.label = QLabel("NORMAL")
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setFont(QFont("Segoe UI", 8, QFont.Bold))
        layout.addWidget(self.label)
        self.set_mode("NORMAL")

    def set_mode(self, mode: str):
        self.current_mode = mode
        color = self.MOOD_COLORS.get(mode, QColor(128, 128, 128))
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {color.name()};
                border-radius: 12px;
            }}
            QLabel {{
                color: white;
                background: transparent;
            }}
        """)
        self.label.setText(mode)

    def sizeHint(self):
        return QSize(80, 24)


class AngerMeter(QWidget):
    """
    Visual representation of anger level.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.anger_level = 0.0
    
    def set_anger(self, level: float):
        """
        Update anger level (0.0-1.0).
        
        Args:
            level: Anger level as float between 0 and 1
        """
        self.anger_level = max(0.0, min(1.0, level))
        self.update()  # Trigger repaint
