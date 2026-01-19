from PySide6.QtWidgets import QLabel, QWidget
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, QPoint

from emi_desktop.ui.chat_window import ChatWindow
from emi_desktop.adapter import EmiAdapter


class BodyWindow(QWidget):
    def __init__(self):
        super().__init__()

        # Window flags: frameless, always on top
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint
        )

        self.setAttribute(Qt.WA_TranslucentBackground)

        self.adapter = EmiAdapter()
        self.chat_window = None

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

    # ---------------- Mouse Events ----------------

    def mousePressEvent(self, event):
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
        if self.chat_window and self.chat_window.isVisible():
            self.chat_window.close()
            self.chat_window = None
            return

        self.chat_window = ChatWindow(self.adapter)

        # Position chat window near avatar
        geo = self.geometry()
        self.chat_window.move(
            geo.x() + geo.width() + 10,
            geo.y()
        )

        self.chat_window.show()
