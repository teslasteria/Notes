"""
PyQt6 notes application with a retro coffee theme.

Notes are stored in a JSON file. Each note has a title, body text,
and creation timestamp. The UI lets you create, edit, delete, and
search notes.
"""

from datetime import datetime

from PyQt6 import QtCore, QtGui, QtWidgets
from .file_handling import _load_notes, _save_notes


class NotesWindow(QtWidgets.QMainWindow):
    """Main window for browsing and editing notes."""

    def __init__(self) -> None:
        """Initialise the window, widgets and connections."""
        super().__init__()
        self.setWindowTitle("Notes")
        self.resize(1000, 650)

        # In‑memory list of note dictionaries.
        self._notes = _load_notes()

        central = QtWidgets.QWidget()
        self.setCentralWidget(central)

        # main title of the app (full width, so left and right panels align below)
        main_title = QtWidgets.QLabel()
        main_title.setText('Notes')
        title_font = QtGui.QFont()
        title_font.setPointSize(22)
        title_font.setBold(True)
        main_title.setFont(title_font)

        root_layout = QtWidgets.QVBoxLayout(central)
        root_layout.setContentsMargins(16, 16, 16, 16)
        root_layout.setSpacing(16)
        root_layout.addWidget(main_title)

        main_layout = QtWidgets.QHBoxLayout()
        main_layout.setSpacing(16)

        # Left pane: search box, list of notes, note actions.
        left_panel = QtWidgets.QVBoxLayout()
        left_panel.setSpacing(8)
        root_layout.addLayout(main_layout)
        main_layout.addLayout(left_panel, 1)

        search_layout = QtWidgets.QHBoxLayout()
        self.search_edit = QtWidgets.QLineEdit()
        self.search_edit.setPlaceholderText("Search notes...")
        self.search_edit.textChanged.connect(self.filter_notes)
        search_layout.addWidget(self.search_edit)
        left_panel.addLayout(search_layout)

        self.list_widget = QtWidgets.QListWidget()
        self.list_widget.itemSelectionChanged.connect(self.on_selection_changed)
        left_panel.addWidget(self.list_widget, 1)

        left_buttons = QtWidgets.QHBoxLayout()
        self.new_button = QtWidgets.QPushButton("New")
        self.new_button.setObjectName("newButton")
        self.delete_button = QtWidgets.QPushButton("Delete")
        self.delete_button.setObjectName("deleteButton")
        left_buttons.addWidget(self.new_button)
        left_buttons.addWidget(self.delete_button)
        left_panel.addLayout(left_buttons)

        # Right pane: title input, note body editor, save button.
        right_panel = QtWidgets.QVBoxLayout()
        right_panel.setSpacing(8)
        main_layout.addLayout(right_panel, 2)

        self.title_edit = QtWidgets.QLineEdit()
        self.title_edit.setPlaceholderText("Title of note...")
        right_panel.addWidget(self.title_edit)

        self.text_edit = QtWidgets.QTextEdit()
        font = QtGui.QFont()
        font.setPointSize(11)
        self.text_edit.setFont(font)
        right_panel.addWidget(self.text_edit, 1)

        bottom_buttons = QtWidgets.QHBoxLayout()
        bottom_buttons.addStretch()
        self.save_button = QtWidgets.QPushButton("Save")
        self.save_button.setObjectName("saveButton")
        bottom_buttons.addWidget(self.save_button)
        right_panel.addLayout(bottom_buttons)

        # Wire up actions.
        self.new_button.clicked.connect(self.new_note)
        self.delete_button.clicked.connect(self.delete_note)
        self.save_button.clicked.connect(self.save_current_note)

        # Start with all notes visible.
        self._filtered_indices = list(range(len(self._notes)))
        self.refresh_list()

        self.apply_style()

    def apply_style(self) -> None:
        """Apply a retro coffee‑inspired light theme to the widgets."""
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #ffffff; /* light coffee cream */
            }
            QLabel {
                color: #030E3A
            }
            QListWidget {
                background-color: #fffaf3;
                color: #3b2a21;
                border: 1px solid #d3bfa4;
                padding: 6px;
                border-radius: 6px;
            }
            QTextEdit {
                background-color: #fffdf8;
                color: #3b2a21;
                border: 1px solid #d3bfa4;
                padding: 10px;
                border-radius: 8px;
            }
            QLineEdit {
                background-color: #fffdf8;
                color: #3b2a21;
                border: 1px solid #d3bfa4;
                padding: 4px 8px;
                border-radius: 10px;
            }
            QPushButton {
                color: #ffffff;
                border: none;
                padding: 8px 18px;
                border-radius: 14px; /* retro rounded */
                font-weight: 600;
            }
            QPushButton#newButton {
                background-color: #2f7d32; /* retro green */
            }
            QPushButton#newButton:hover {
                background-color: #379b3a;
            }
            QPushButton#newButton:pressed {
                background-color: #256428;
            }
            QPushButton#deleteButton {
                background-color: #b3261e; /* retro red */
            }
            QPushButton#deleteButton:hover {
                background-color: #cf3b33;
            }
            QPushButton#deleteButton:pressed {
                background-color: #8f1d17;
            }
            QPushButton#saveButton {
                background-color: #1f5fbf; /* retro blue */
            }
            QPushButton#saveButton:hover {
                background-color: #2f73d1;
            }
            QPushButton#saveButton:pressed {
                background-color: #184b93;
            }
            """
        )

    def refresh_list(self) -> None:
        """Refresh the visible list of notes using the filtered indices."""
        self.list_widget.clear()
        for idx in self._filtered_indices:
            note = self._notes[idx]
            title = (note.get("title") or "").strip()
            text = (note.get("text") or "").strip()
            created = note.get("created_at", "")[:16]

            # Fallback: derive title from first line of the body.
            if not title:
                title = text.splitlines()[0] if text else "(no title)"
            if len(title) > 50:
                title = title[:47] + "..."

            item = QtWidgets.QListWidgetItem(f"{title}  [{created}]")
            item.setData(QtCore.Qt.ItemDataRole.UserRole, idx)
            self.list_widget.addItem(item)

    def filter_notes(self) -> None:
        """Filter notes by search text, matching either title or body."""
        query = self.search_edit.text().strip().lower()
        if not query:
            self._filtered_indices = list(range(len(self._notes)))
        else:
            self._filtered_indices = []
            for i, note in enumerate(self._notes):
                title = (note.get("title") or "").lower()
                text = (note.get("text") or "").lower()
                if query in title or query in text:
                    self._filtered_indices.append(i)
        self.refresh_list()

    def on_selection_changed(self) -> None:
        """Load the selected note into the editors."""
        items = self.list_widget.selectedItems()
        if not items:
            self.title_edit.clear()
            self.text_edit.clear()
            return

        item = items[0]
        idx = item.data(QtCore.Qt.ItemDataRole.UserRole)
        note = self._notes[idx]
        self.title_edit.setText(note.get("title", ""))
        self.text_edit.setPlainText(note.get("text", ""))

    def new_note(self) -> None:
        """Clear editors and selection for composing a new note."""
        self.list_widget.clearSelection()
        self.title_edit.clear()
        self.text_edit.clear()
        self.text_edit.setFocus()

    def save_current_note(self) -> None:
        """
        Save the current note.

        If a note is selected, it is updated in place. Otherwise, a new
        note is appended to the list.
        """
        title = self.title_edit.text().strip()
        text = self.text_edit.toPlainText().strip()

        # Ignore completely empty notes.
        if not title and not text:
            return

        # Provide a sensible default title when only text is entered.
        if not title and text:
            first_line = text.splitlines()[0]
            title = first_line[:50] or "Untitled note"

        items = self.list_widget.selectedItems()
        if items:
            # Update existing note.
            item = items[0]
            idx = item.data(QtCore.Qt.ItemDataRole.UserRole)
            self._notes[idx]["title"] = title
            self._notes[idx]["text"] = text
            if "created_at" not in self._notes[idx]:
                self._notes[idx]["created_at"] = datetime.now().isoformat(
                    timespec="seconds"
                )
        else:
            # Create a new note.
            note = {
                "title": title,
                "text": text,
                "created_at": datetime.now().isoformat(timespec="seconds"),
            }
            self._notes.append(note)

        _save_notes(self._notes)
        self.filter_notes()

    def delete_note(self) -> None:
        """Delete the selected note after user confirmation."""
        items = self.list_widget.selectedItems()
        if not items:
            return
        item = items[0]
        idx = item.data(QtCore.Qt.ItemDataRole.UserRole)

        reply = QtWidgets.QMessageBox.question(
            self,
            "Delete note",
            "Are you sure you want to delete this note?",
            QtWidgets.QMessageBox.StandardButton.Yes
            | QtWidgets.QMessageBox.StandardButton.No,
        )
        if reply != QtWidgets.QMessageBox.StandardButton.Yes:
            return

        self._notes.pop(idx)
        _save_notes(self._notes)
        self.filter_notes()
        self.title_edit.clear()
        self.text_edit.clear()