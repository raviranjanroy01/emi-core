"""
Desktop UI Theme Configuration
Defines colors, fonts, and styling for the Emi Desktop interface.
"""

from PySide6.QtGui import QColor, QFont


class Theme:
    """
    Centralized theme configuration.
    """
    
    # Color palette
    PRIMARY_COLOR = QColor(80, 160, 200)        # Cool blue
    SECONDARY_COLOR = QColor(200, 100, 100)    # Warm red
    BACKGROUND_COLOR = QColor(240, 240, 245)   # Light gray-blue
    TEXT_COLOR = QColor(40, 40, 40)             # Dark gray
    ACCENT_COLOR = QColor(255, 200, 0)          # Gold
    
    # Emotional state colors
    EMOTION_COLORS = {
        "positive": QColor(100, 200, 100),      # Green
        "neutral": QColor(150, 150, 150),       # Gray
        "negative": QColor(200, 100, 100),      # Red
    }
    
    # Response mode colors
    MODE_COLORS = {
        "NORMAL": QColor(100, 200, 100),        # Green
        "SHORT": QColor(200, 180, 100),         # Yellow
        "COLD": QColor(100, 150, 200),          # Blue
        "REFUSAL": QColor(200, 100, 100),       # Red
        "SILENT": QColor(100, 100, 100),        # Gray
    }
    
    # Fonts
    FONT_FAMILY = "Segoe UI"
    FONT_TITLE = QFont(FONT_FAMILY, 14, QFont.Bold)
    FONT_BODY = QFont(FONT_FAMILY, 11)
    FONT_SMALL = QFont(FONT_FAMILY, 9)
    
    # Spacing and sizing
    MARGIN = 10
    PADDING = 8
    BORDER_RADIUS = 4
    ICON_SIZE = 24
    ANIMATION_DURATION = 300  # milliseconds
    
    @staticmethod
    def get_stylesheet() -> str:
        """
        Get complete QSS stylesheet for the application.
        
        Returns:
            Complete stylesheet string
        """
        return f"""
        QMainWindow {{
            background-color: {Theme.BACKGROUND_COLOR.name()};
        }}
        
        QLabel {{
            color: {Theme.TEXT_COLOR.name()};
        }}
        
        QMenuBar {{
            background-color: {Theme.BACKGROUND_COLOR.name()};
            color: {Theme.TEXT_COLOR.name()};
        }}
        
        QMenuBar::item:selected {{
            background-color: {Theme.PRIMARY_COLOR.name()};
            color: white;
        }}
        """
