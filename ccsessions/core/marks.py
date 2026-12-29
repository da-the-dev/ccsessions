"""Sessions marked for deletion.

A mark is a file named after the session id in <config dir>/delete-marks/.
The /delete mod for Claude Code writes the same files. A mark only tags a
session: nothing is removed until it is deleted from here.
"""

from __future__ import annotations

from .paths import claude_config_dir

MARKS_DIR = claude_config_dir() / "delete-marks"


def marked_ids() -> set[str]:
    try:
        return {p.name for p in MARKS_DIR.iterdir() if p.is_file()}
    except OSError:
        return set()


def set_mark(session_id: str, marked: bool) -> None:
    """Add or remove a mark. Raises OSError when it cannot be written."""
    path = MARKS_DIR / session_id
    if marked:
        MARKS_DIR.mkdir(parents=True, exist_ok=True)
        path.touch()
    else:
        path.unlink(missing_ok=True)
