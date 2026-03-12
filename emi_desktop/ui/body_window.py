from PySide6.QtWidgets import QLabel, QWidget, QMenu, QApplication
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, QPoint, QTimer
from pathlib import Path
import logging

from emi_desktop.ui.chat_window import ChatWindow
from emi_desktop.ui.visualizer_window import VisualizerWindow
from emi_desktop.adapter import EmiAdapter
from emi_desktop.ui.emotion_map import map_ui_mood

logger = logging.getLogger(__name__)


class BodyWindow(QWidget):
    def __init__(self):
        super().__init__()

        # Get asset directory (relative to this file)
        self.asset_dir = Path(__file__).parent.parent / "assets"

        # Image initialization with absolute paths
        self.sprites = {
            "idle": self.asset_dir / "emi_idle.png",
            "happy": self.asset_dir / "emi_happy.png",
            "thinking": self.asset_dir / "emi_thinking.png",
            "angry": self.asset_dir / "emi_angry.png",
            "sad": self.asset_dir / "emi_crying.png",
            "sleeping": self.asset_dir / "emi_sleeping.png",
        }

        self.current_mood = "idle"

        # Window flags: frameless, always on top
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint
        )

        self.setAttribute(Qt.WA_TranslucentBackground)

        self.adapter = EmiAdapter()
        self.chat_window = ChatWindow(self.adapter)
        self.chat_window.hide()

        # Visualizer window (toggled with middle-click or V key)
        self.visualizer = VisualizerWindow()
        self.visualizer.hide()

        # Update sprite + visualizer immediately after every reply
        self.chat_window.reply_received.connect(self._on_reply)

        # Avatar image
        self.label = QLabel(self)
        pixmap = self._load_sprite("idle")
        if pixmap and not pixmap.isNull():
            self.label.setPixmap(pixmap)
            self.label.adjustSize()
            self.resize(pixmap.width(), pixmap.height())
        else:
            logger.warning("Failed to load initial sprite, using default size")
            self.resize(128, 128)

        # Drag / click tracking
        self._mouse_press_pos = None
        self._mouse_move_pos = None
        self._dragging = False

        # Polling timer for mood updates (fallback — signal is primary)
        self.mood_timer = QTimer(self)
        self.mood_timer.timeout.connect(self.poll_emotion)
        self.mood_timer.start(500)  # ms

    # ---- Sprite helpers ----

    def _load_sprite(self, mood: str) -> QPixmap:
        """Safely load sprite with validation."""
        path = self.sprites.get(mood)
        if not path:
            logger.warning(f"Unknown mood: {mood}")
            return QPixmap()

        if not Path(path).exists():
            logger.error(f"Sprite file not found: {path}")
            return QPixmap()

        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            logger.error(f"Failed to load pixmap: {path}")
            return QPixmap()

        return pixmap

    def update_sprite(self, mood: str) -> bool:
        """Update avatar sprite if the mood changed."""
        if mood == self.current_mood:
            return True

        if mood not in self.sprites:
            logger.warning(f"Invalid mood: {mood}")
            return False

        pixmap = self._load_sprite(mood)
        if pixmap.isNull():
            logger.warning(f"Could not load sprite for mood: {mood}")
            return False

        self.label.setPixmap(pixmap)
        self.label.adjustSize()
        self.resize(pixmap.width(), pixmap.height())
        self.current_mood = mood
        logger.debug(f"Sprite changed → {mood}")
        return True

    def _on_reply(self):
        """Called immediately after each Emi reply — updates sprite and visualizer."""
        snapshot = self.adapter.get_last_snapshot()
        self.poll_emotion(snapshot)
        self.visualizer.feed_snapshot(snapshot)

    def poll_emotion(self, snapshot=None):
        """Update sprite from snapshot (or fetch latest if none given)."""
        try:
            if snapshot is None:
                snapshot = self.adapter.get_last_snapshot()
            mood = map_ui_mood(snapshot)
            self.update_sprite(mood)
        except Exception as e:
            logger.error(f"Error in poll_emotion: {e}")

    # ---- Chat window positioning ----

    def position_chat(self):
        """Position chat window next to avatar."""
        geo = self.geometry()
        self.chat_window.move(
            geo.x() + geo.width() + 10,
            geo.y()
        )

    # ---- Qt event overrides ----

    def moveEvent(self, event):
        if self.chat_window.isVisible():
            self.position_chat()
        super().moveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self._show_context_menu(event.globalPosition().toPoint())
            return

        if event.button() == Qt.MiddleButton:
            self.toggle_visualizer()
            return

        if event.button() == Qt.LeftButton:
            self._mouse_press_pos = event.globalPosition().toPoint()
            self._mouse_move_pos = self.pos()
            self._dragging = False

    def mouseMoveEvent(self, event):
        if self._mouse_press_pos is None:
            return

        delta = event.globalPosition().toPoint() - self._mouse_press_pos

        if delta.manhattanLength() > 5:
            self._dragging = True
            self.move(self._mouse_move_pos + delta)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            if not self._dragging:
                self.on_avatar_clicked()

            self._mouse_press_pos = None
            self._mouse_move_pos = None
            self._dragging = False

    def on_avatar_clicked(self):
        """Toggle chat window on avatar click."""
        if self.chat_window.isVisible():
            self.chat_window.hide()
        else:
            self.position_chat()
            self.chat_window.show()

    def toggle_visualizer(self):
        """Show / hide the real-time emotion visualizer."""
        if self.visualizer.isVisible():
            self.visualizer.hide()
        else:
            # Position to the left of avatar
            geo = self.geometry()
            self.visualizer.move(
                max(0, geo.x() - self.visualizer.width() - 10),
                geo.y(),
            )
            self.visualizer.show()

    def _show_context_menu(self, pos):
        """Right-click context menu."""
        menu = QMenu(self)

        if self.chat_window.isVisible():
            chat_action = menu.addAction("Close Chat")
        else:
            chat_action = menu.addAction("Open Chat")

        viz_action = menu.addAction("Toggle Visualizer")
        menu.addSeparator()
        reset_action = menu.addAction("Reset Session")
        menu.addSeparator()
        exit_action = menu.addAction("Exit")

        action = menu.exec(pos)
        if action is None:
            return
        if action == chat_action:
            self.on_avatar_clicked()
        elif action == viz_action:
            self.toggle_visualizer()
        elif action == reset_action:
            self.adapter.reset_session()
        elif action == exit_action:
            QApplication.quit()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_V:
            self.toggle_visualizer()
            return
        if event.key() == Qt.Key_Escape:
            self.close()

