import os
import json


NOTES_FILE = "notes.json"


def _load_notes():
    """
    Load notes from the JSON file.

    Returns:
        list[dict]: List of note objects. Missing fields such as
        'title' are handled gracefully by the UI.
    """
    if not os.path.exists(NOTES_FILE):
        return []
    try:
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
    except (json.JSONDecodeError, OSError):
        return []


def _save_notes(notes):
    """
    Persist the given list of notes to the JSON file.

    Args:
        notes (list[dict]): Notes to write to disk.
    """
    with open(NOTES_FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False, indent=2)