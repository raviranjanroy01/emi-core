import html as html_mod
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextBrowser, QLineEdit,
    QLabel, QPushButton,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPainter, QPainterPath, QCursor

from emi_desktop.ui.theme import Theme
from emi_desktop.ui.widgets import MoodIndicator


class ChatWindow(QWidget):
    reply_received = Signal()
    RESIZE_MARGIN = 6

    def __init__(self, adapter):
        super().__init__()
        self.adapter = adapter

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMinimumSize(300, 350)
        self.resize(380, 480)
        self.setMouseTracking(True)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 10, 14, 14)
        main_layout.setSpacing(0)

        # ── Title bar ──
        title_bar = QHBoxLayout()
        title_bar.setContentsMargins(0, 0, 0, 6)

        self.title_label = QLabel("Emi")
        self.title_label.setFont(Theme.FONT_TITLE)
        self.title_label.setStyleSheet(
            f"color: {Theme.PRIMARY_COLOR.name()}; background: transparent;"
        )

        self.mood_indicator = MoodIndicator()
        self.mood_indicator.setFixedSize(80, 24)

        self.close_btn = QPushButton("\u2715")
        self.close_btn.setFixedSize(28, 28)
        self.close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent; color: {Theme.TEXT_SECONDARY.name()};
                font-size: 16px; border: none; border-radius: 14px;
            }}
            QPushButton:hover {{
                background: {Theme.SECONDARY_COLOR.name()}; color: white;
            }}
        """)
        self.close_btn.clicked.connect(self.hide)

        title_bar.addWidget(self.title_label)
        title_bar.addStretch()
        title_bar.addWidget(self.mood_indicator)
        title_bar.addWidget(self.close_btn)
        main_layout.addLayout(title_bar)

        # ── Chat output (HTML message bubbles) ──
        self.output = QTextBrowser()
        self.output.setReadOnly(True)
        self.output.setOpenLinks(False)
        self.output.setStyleSheet(f"""
            QTextBrowser {{
                background-color: {Theme.SURFACE_COLOR.name()};
                border: none; padding: 8px; border-radius: 12px;
            }}
        """)
        self._messages_html = ""
        self.output.setHtml(self._build_html())
        main_layout.addWidget(self.output, 1)

        # ── Input area ──
        input_layout = QHBoxLayout()
        input_layout.setContentsMargins(0, 8, 0, 0)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Type and press Enter\u2026")
        self.input.setFont(Theme.FONT_BODY)

        self.send_btn = QPushButton("\u2192")
        self.send_btn.setFixedSize(36, 36)
        self.send_btn.setStyleSheet(f"""
            QPushButton {{
                background: {Theme.PRIMARY_COLOR.name()};
                color: white; font-size: 16px; font-weight: bold;
                border-radius: 18px; border: none;
            }}
            QPushButton:hover {{
                background: {Theme.PRIMARY_COLOR.lighter(120).name()};
            }}
        """)
        self.send_btn.clicked.connect(self.on_send)

        input_layout.addWidget(self.input, 1)
        input_layout.addWidget(self.send_btn)
        main_layout.addLayout(input_layout)

        self.input.returnPressed.connect(self.on_send)

        # ── Resize / drag state ──
        self._resize_edge = None
        self._resize_start_pos = None
        self._resize_start_geo = None
        self._drag_pos = None

    # ── HTML helpers ──

    def _build_html(self):
        bg = Theme.SURFACE_COLOR.name()
        return (
            f"<html><head><style>"
            f"body {{ margin:0; padding:4px; font-family:'{Theme.FONT_FAMILY}',sans-serif;"
            f" font-size:11pt; color:{Theme.TEXT_COLOR.name()}; background:{bg}; }}"
            f".msg {{ margin:6px 0; padding:8px 12px; border-radius:12px;"
            f" max-width:85%; line-height:1.4; word-wrap:break-word; display:inline-block; text-align:left; }}"
            f".user {{ background:{Theme.USER_BUBBLE.name()}; color:{Theme.USER_TEXT.name()};"
            f" border-bottom-right-radius:4px; }}"
            f".emi {{ background:{Theme.EMI_BUBBLE.name()}; color:{Theme.EMI_TEXT.name()};"
            f" border-bottom-left-radius:4px; }}"
            f".ts {{ font-size:8pt; color:#888; margin-top:2px; }}"
            f"</style></head><body>{self._messages_html}</body></html>"
        )

    def _append_message(self, text, sender):
        ts = datetime.now().strftime("%H:%M")
        cls = "user" if sender == "user" else "emi"
        align = "right" if sender == "user" else "left"
        label = "You" if sender == "user" else "Emi"
        safe = html_mod.escape(text)

        self._messages_html += (
            f'<div style="text-align:{align}; margin:6px 0;">'
            f'<div class="msg {cls}">'
            f"<div>{safe}</div>"
            f'<div class="ts">{label} \u00b7 {ts}</div>'
            f"</div></div>"
        )
        self.output.setHtml(self._build_html())
        sb = self.output.verticalScrollBar()
        sb.setValue(sb.maximum())

    # ── Send ──

    def on_send(self):
        text = self.input.text().strip()
        if not text:
            return

        self._append_message(text, "user")
        self.input.clear()

        reply = self.adapter.send(text)
        if reply:
            self._append_message(reply, "emi")

        snapshot = self.adapter.get_last_snapshot()
        if snapshot and isinstance(snapshot, dict):
            mode = snapshot.get("response_mode", "NORMAL")
            self.mood_indicator.set_mode(mode)

        self.reply_received.emit()

    def update_mood(self, mode: str):
        self.mood_indicator.set_mode(mode)

    # ── Rounded background ──

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(self.rect(), Theme.BORDER_RADIUS, Theme.BORDER_RADIUS)
        painter.fillPath(path, Theme.BACKGROUND_COLOR)

    # ── Resize / drag ──

    def _edge_at(self, pos):
        m = self.RESIZE_MARGIN
        r = self.rect()
        edge = 0
        if pos.x() < m:
            edge |= 1
        if pos.x() > r.width() - m:
            edge |= 2
        if pos.y() < m:
            edge |= 8
        if pos.y() > r.height() - m:
            edge |= 4
        return edge

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        edge = self._edge_at(event.position().toPoint())
        if edge:
            self._resize_edge = edge
            self._resize_start_pos = event.globalPosition().toPoint()
            self._resize_start_geo = self.geometry()
        elif event.position().y() < 40:
            self._drag_pos = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event):
        pos = event.position().toPoint()

        if self._resize_edge and self._resize_start_pos:
            delta = event.globalPosition().toPoint() - self._resize_start_pos
            geo = self._resize_start_geo
            ng = self.geometry()
            if self._resize_edge & 2:
                ng.setWidth(max(self.minimumWidth(), geo.width() + delta.x()))
            if self._resize_edge & 1:
                ng.setLeft(min(geo.right() - self.minimumWidth(), geo.left() + delta.x()))
            if self._resize_edge & 4:
                ng.setHeight(max(self.minimumHeight(), geo.height() + delta.y()))
            if self._resize_edge & 8:
                ng.setTop(min(geo.bottom() - self.minimumHeight(), geo.top() + delta.y()))
            self.setGeometry(ng)
            return

        if self._drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            return

        # Cursor shape
        edge = self._edge_at(pos)
        cursors = {
            1: Qt.SizeHorCursor, 2: Qt.SizeHorCursor,
            4: Qt.SizeVerCursor, 8: Qt.SizeVerCursor,
            5: Qt.SizeBDiagCursor, 10: Qt.SizeBDiagCursor,
            6: Qt.SizeFDiagCursor, 9: Qt.SizeFDiagCursor,
            3: Qt.SizeHorCursor, 12: Qt.SizeVerCursor,
        }
        self.setCursor(QCursor(cursors.get(edge, Qt.ArrowCursor)))

    def mouseReleaseEvent(self, event):
        self._resize_edge = None
        self._resize_start_pos = None
        self._resize_start_geo = None
        self._drag_pos = None