import sys
from PySide6.QtWidgets import QApplication

from emi_desktop.ui.body_window import BodyWindow


def main():
    app = QApplication(sys.argv)

    body = BodyWindow()
    body.show()

    # Open visualizer alongside the avatar on startup
    body.visualizer.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()