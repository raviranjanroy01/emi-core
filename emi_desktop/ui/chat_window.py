from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTextEdit, QLineEdit
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPainterPath


class ChatWindow(QWidget):
    def __init__(self, adapter):
        super().__init__()

        self.adapter = adapter

        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.Tool
        )

        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(360, 420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(8)

        self.output = QTextEdit()
        self.output.setReadOnly(True)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Type and press Enter...")

        layout.addWidget(self.output)
        layout.addWidget(self.input)

        self.input.returnPressed.connect(self.on_send)

    def on_send(self):
        text = self.input.text().strip()
        if not text:
            return

        self.output.append(f"You: {text}")
        self.input.clear()

        reply = self.adapter.send(text)
        if reply:
            self.output.append(f"Emi: {reply}")

    # -------- Rounded background --------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(self.rect(), 16, 16)

        painter.fillPath(path, self.palette().window())