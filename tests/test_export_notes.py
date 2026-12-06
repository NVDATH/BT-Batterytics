"""The notes at the end of the exports."""

import csv
import io
import json
from types import SimpleNamespace

import pytest

HEADERS = ["Device", "Cycle"]
ROWS = [("Buds", "1")]


def test_the_notes_say_how_the_values_were_measured_with_the_numbers_of_the_code(bt):
	notes = bt.stats._export_notes(summary=False, volume=False, detailed=False)
	text = " ".join(notes)
	# the numbers come from the constants of the add-on, so the notes cannot go out of date: the test reads them too
	gap, minimum = bt.stats._USAGE_MAX_GAP_SECONDS // 60, bt.stats._USAGE_MIN_CYCLE_SECONDS // 60
	assert f"more than {gap} minutes" in text and f"shorter than {minimum} minutes" in text
	assert f"at least {bt.stats._USAGE_RECHARGE_RISE} points" in text
	drop, drop_now = bt.stats._STATS_MIN_DROP, bt.stats._STATS_MIN_DROP_NOW
	assert f"fewer than {drop} battery points has no estimate ({drop_now} for the cycle in progress)" in text
	assert "Note column" in text
	# no word about the volume in an export that has none
	assert "olume" not in text


def test_the_notes_about_the_volume_say_what_it_cannot_tell(bt):
	text = " ".join(bt.stats._export_notes(summary=True, volume=True, detailed=False))
	assert "Windows" in text and "muted" in text and "not between devices" in text
	assert "manufacturer" in text and "noise cancelling" in text
	assert "lowest and the highest volume" not in text
	# the summary has its own note, not the one about the Note column
	assert "finished cycles whose time was counted" in text and "Note column" not in text
	detailed = " ".join(bt.stats._export_notes(summary=True, volume=True, detailed=True))
	assert "lowest and the highest volume" in detailed


@pytest.mark.parametrize("fmt", ["text", "markdown", "csv", "tsv", "json", "html"])
def test_every_format_has_the_notes_at_the_end(bt, fmt):
	notes = ["First <note>.", "Second note."]
	text = bt.stats._format_export(fmt, "Cycles", HEADERS, ROWS, notes)
	assert "First" in text and "Second note." in text
	assert text.index("Buds") < text.index("First")
	if fmt == "text":
		assert text.splitlines()[-3:] == ["Notes:", "- First <note>.", "- Second note."]
	if fmt == "markdown":
		assert text.splitlines()[-5:] == ["", "## Notes", "", "- First <note>.", "- Second note."]
	if fmt == "csv":
		parsed = list(csv.reader(io.StringIO(text)))
		assert parsed == [HEADERS, list(ROWS[0]), [], ["Notes"], ["First <note>."], ["Second note."]]
	if fmt == "tsv":
		assert text.split("\r\n")[:-1] == ["Device\tCycle", "Buds\t1", "", "Notes", "First <note>.", "Second note."]
	if fmt == "json":
		data = json.loads(text)
		assert data["notes"] == notes and list(data)[-1] == "notes" and len(data["rows"]) == 1
	if fmt == "html":
		assert "<h2>Notes</h2>" in text and "<li>First &lt;note&gt;.</li>" in text
		assert text.index("</table>") < text.index("<h2>Notes</h2>") < text.index("</body>")


@pytest.mark.parametrize("fmt", ["text", "markdown", "csv", "tsv", "json", "html"])
def test_without_notes_the_export_is_as_before(bt, fmt):
	plain = bt.stats._format_export(fmt, "Cycles", HEADERS, ROWS)
	assert plain == bt.stats._format_export(fmt, "Cycles", HEADERS, ROWS, []) or fmt == "json"
	assert "Notes" not in plain and "notes" not in plain


class _Visible:
	def __init__(self, ids):
		self.ids = ids

	def visibleIds(self):
		return self.ids


def test_the_window_gives_the_notes_the_list_and_the_setting_ask_for(bt, window):
	dialog = window.dialog
	dialog.summaryList = _Visible(["device", "volume"])
	dialog.cyclesList = _Visible(["device", "cycle"])
	dialog._exportNotes, dialog._exportDetailed = True, False
	summary_notes = dialog._exportNotesFor(dialog.summaryList)
	assert summary_notes == bt.stats._export_notes(True, True, False)
	# the volume column is hidden in the cycle list and the values are not detailed: no notes about the volume
	assert dialog._exportNotesFor(dialog.cyclesList) == bt.stats._export_notes(False, False, False)
	# detailed values have the volume whatever the columns
	dialog._exportDetailed = True
	assert dialog._exportNotesFor(dialog.cyclesList) == bt.stats._export_notes(False, True, True)
	# turned off
	dialog._exportNotes = False
	assert dialog._exportNotesFor(dialog.summaryList) == []


def test_the_notes_are_on_by_default_and_the_choice_is_kept(bt, window):
	assert bt.conf["statsExportNotes"] is True
	window.dialog._setExportNotes(False)
	assert window.dialog._exportNotes is False and bt.conf["statsExportNotes"] is False
