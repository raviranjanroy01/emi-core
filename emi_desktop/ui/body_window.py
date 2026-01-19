from PySide6.QtWidgets import QLabel, QWidget
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, QPoint

from emi_desktop.ui.chat_window import ChatWindow
from emi_desktop.adapter import EmiAdapter

from emi_desktop.ui.emotion_map import map_ui_mood
from PySide6.QtCore import QTimer


class BodyWindow(QWidget):
    def __init__(self):
        super().__init__()

        # Image initialization
        self.sprites = {
            "idle": "emi_desktop/assets/emi_idle.png",
            "happy": "emi_desktop/assets/emi_happy.png",
            "thinking": "emi_desktop/assets/emi_thinking.png",
            "angry": "emi_desktop/assets/emi_angry.png",
            "sad": "emi_desktop/assets/emi_crying.png",
            "sleeping": "emi_desktop/assets/emi_sleeping.png",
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


        # Avatar image
        self.label = QLabel(self)
        pixmap = QPixmap("emi_desktop/assets/emi_idle.png")
        self.label.setPixmap(pixmap)
        self.label.adjustSize()

        self.resize(pixmap.width(), pixmap.height())


        # Drag / click tracking
        self._mouse_press_pos = None
        self._mouse_move_pos = None
        self._dragging = False

        # Polling timer for mood updates
        self.mood_timer = QTimer(self)
        self.mood_timer.timeout.connect(self.poll_emotion)
        self.mood_timer.start(300)  # ms

    # -----HELPRT FUNCTION ------
    def update_sprite(self, mood: str):
        if mood == self.current_mood:
            return

        path = self.sprites.get(mood)
        if not path:
            return

        pixmap = QPixmap(path)
        self.label.setPixmap(pixmap)
        self.label.adjustSize()
        self.resize(pixmap.width(), pixmap.height())

        self.current_mood = mood
    # ----polling function ----
    def poll_emotion(self):
        snapshot = self.adapter.get_last_snapshot()
        mood = map_ui_mood(snapshot)
        self.update_sprite(mood)
    # anchoring helper
    def position_chat(self):
        geo = self.geometry()
        self.chat_window.move(
            geo.x() + geo.width() + 10,
            geo.y()
        )
    # Override move event
    def moveEvent(self, event):
        if self.chat_window.isVisible():
            self.position_chat()
        super().moveEvent(event)


    # ---------------- Mouse Events ----------------
    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self.close()
            return

        if event.button() == Qt.LeftButton:
            self._mouse_press_pos = event.globalPosition().toPoint()
            self._mouse_move_pos = self.pos()
            self._dragging = False

    def mouseMoveEvent(self, event):
        if self._mouse_press_pos is None:
            return

        delta = event.globalPosition().toPoint() - self._mouse_press_pos

        # Threshold to distinguish click vs drag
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

    # ---------------- Click Action ----------------

    def on_avatar_clicked(self):
        if self.chat_window.isVisible():
            self.chat_window.hide()
        else:
            self.position_chat()
            self.chat_window.show()
    
    # exit handling
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()

