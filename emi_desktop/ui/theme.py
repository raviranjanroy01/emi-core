"""Desktop UI Theme Configuration — Dark theme for Emi Desktop."""

from PySide6.QtGui import QColor, QFont


class Theme:
    """Centralized dark-theme configuration."""

    # Color palette — dark
    PRIMARY_COLOR = QColor(80, 160, 200)
    SECONDARY_COLOR = QColor(200, 100, 100)
    BACKGROUND_COLOR = QColor(30, 30, 30)
    SURFACE_COLOR = QColor(37, 37, 37)
    INPUT_COLOR = QColor(46, 46, 46)
    TEXT_COLOR = QColor(220, 220, 220)
    TEXT_SECONDARY = QColor(156, 163, 175)
    ACCENT_COLOR = QColor(255, 200, 0)
    BORDER_COLOR = QColor(60, 60, 60)
    USER_BUBBLE = QColor(30, 58, 95)
    EMI_BUBBLE = QColor(58, 30, 30)
    USER_TEXT = QColor(125, 211, 252)
    EMI_TEXT = QColor(252, 165, 165)

    EMOTION_COLORS = {
        "positive": QColor(100, 200, 100),
        "neutral": QColor(150, 150, 150),
        "negative": QColor(200, 100, 100),
    }

    MODE_COLORS = {
        "NORMAL": QColor(100, 200, 100),
        "SHORT": QColor(200, 180, 100),
        "COLD": QColor(100, 150, 200),
        "REFUSAL": QColor(200, 100, 100),
        "SILENT": QColor(100, 100, 100),
    }

    FONT_FAMILY = "Segoe UI"
    FONT_TITLE = QFont(FONT_FAMILY, 14, QFont.Bold)
    FONT_BODY = QFont(FONT_FAMILY, 11)
    FONT_SMALL = QFont(FONT_FAMILY, 9)
    FONT_TIMESTAMP = QFont(FONT_FAMILY, 8)

    MARGIN = 10
    PADDING = 8
    BORDER_RADIUS = 16
    ICON_SIZE = 24
    ANIMATION_DURATION = 300

    @staticmethod
    def get_stylesheet() -> str:
        return f"""
        QWidget {{
            color: {Theme.TEXT_COLOR.name()};
            font-family: "{Theme.FONT_FAMILY}";
        }}
        QLabel {{
            color: {Theme.TEXT_COLOR.name()};
            background: transparent;
        }}
        QLineEdit {{
            background-color: {Theme.INPUT_COLOR.name()};
            border: none;
            padding: 8px;
            color: {Theme.TEXT_COLOR.name()};
            border-radius: 8px;
        }}
        QPushButton {{
            background-color: {Theme.INPUT_COLOR.name()};
            color: {Theme.TEXT_COLOR.name()};
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
        }}
        QPushButton:hover {{
            background-color: {Theme.PRIMARY_COLOR.name()};
        }}
        QMenu {{
            background-color: {Theme.SURFACE_COLOR.name()};
            color: {Theme.TEXT_COLOR.name()};
            border: 1px solid {Theme.BORDER_COLOR.name()};
            padding: 4px;
            border-radius: 6px;
        }}
        QMenu::item {{
            padding: 6px 24px;
            border-radius: 3px;
        }}
        QMenu::item:selected {{
            background-color: {Theme.PRIMARY_COLOR.name()};
        }}
        QMenu::separator {{
            height: 1px;
            background: {Theme.BORDER_COLOR.name()};
            margin: 4px 8px;
        }}
        """
