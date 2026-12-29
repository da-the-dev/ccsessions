from __future__ import annotations

import asyncio
from pathlib import Path
from unittest.mock import patch

from conftest import SID
from textual.widgets import DataTable

import ccsessions.ui.app as appmod
from ccsessions.core import marks
from ccsessions.core.discovery import discover_projects
from ccsessions.core.manage import delete_session
from ccsessions.ui.app import CCSessionsApp, ConfirmScreen


def test_mark_round_trip() -> None:
    assert marks.marked_ids() == set()
    marks.set_mark(SID, True)
    assert marks.marked_ids() == {SID}
    marks.set_mark(SID, False)
    marks.set_mark(SID, False)
    assert marks.marked_ids() == set()


def test_discovery_reads_marks_and_delete_clears_them(fake_base: Path) -> None:
    marks.set_mark(SID, True)
    session = discover_projects(base=fake_base)[0].sessions[0]
    assert session.is_marked
    delete_session(session)
    assert marks.marked_ids() == set()


async def _mark_then_delete(base: Path) -> None:
    app = CCSessionsApp()
    scan = lambda **_kw: discover_projects(base=base)
    with patch.object(appmod, "discover_projects", scan):
        async with app.run_test(size=(120, 40)) as pilot:
            await app.workers.wait_for_complete()
            await pilot.pause()
            await pilot.press("tab")
            await pilot.press("m")
            await pilot.pause()
            assert marks.marked_ids() == {SID}
            table = app.query_one("#sessions-table", DataTable)
            assert str(table.get_row_at(0)[1]).startswith("DEL ")

            await pilot.press("m")
            await pilot.pause()
            assert marks.marked_ids() == set()

            await pilot.press("m")
            await pilot.press("D")
            await pilot.pause()
            assert isinstance(app.screen, ConfirmScreen)
            await pilot.press("y")
            await app.workers.wait_for_complete()
            await pilot.pause()
            assert not (base / "-tmp-fake-project" / f"{SID}.jsonl").exists()
            assert marks.marked_ids() == set()


def test_mark_and_delete_marked_in_the_app(fake_base: Path) -> None:
    asyncio.run(_mark_then_delete(fake_base))
