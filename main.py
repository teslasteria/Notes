from PyQt6 import QtWidgets
from src.business_logic import NotesWindow


def main() -> None:
    """Application entry point."""
    app = QtWidgets.QApplication([])
    window = NotesWindow()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
