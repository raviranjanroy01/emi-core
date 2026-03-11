from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTextEdit, QLineEdit
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPainter, QPainterPath


class ChatWindow(QWidget):
    # Emitted after each Emi reply so BodyWindow can update the sprite immediately
    reply_received = Signal()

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

        self.setStyleSheet("""
        QWidget {
            background-color: #1e1e1e;
            color: #dddddd;
            border-radius: 16px;
        }
        QTextEdit {
            background-color: #252525;
            border: none;
            padding: 6px;
        }
        QLineEdit {
            background-color: #2e2e2e;
            border: none;
            padding: 6px;
        }
    """)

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

        # Notify BodyWindow to update sprite immediately
        self.reply_received.emit()

    # -------- Rounded background --------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(self.rect(), 16, 16)

        painter.fillPath(path, self.palette().window())