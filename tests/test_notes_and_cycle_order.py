"""Notes for the cycles, and the manual order of the cycles whatever the sort."""

import json
from types import SimpleNamespace


def _record(number, secs, **extra):
	return {
		"end": float(number),
		"secs": float(secs),
		"from": 100,
		"to": 40,
		"pos": -float(number - 1),
		"elapsed": False,
		**extra,
	}


def test_the_note_of_the_cycle_in_progress_goes_with_the_cycle_when_it_finishes(bt, device):
	tracker = bt.usage.UsageTracker()
	t = 1_000_000.0
	tracker.update([device(100)], now=t)
	tracker.set_note("AA", None, "new battery")
	# one hour of use, then the device is recharged
	for step, level in enumerate((90, 80, 70, 60), start=1):
		tracker.update([device(level)], now=t + step * 900)
	assert tracker._data["AA"]["note"] == "new battery"
	tracker.update([device(100)], now=t + 5 * 900)
	entry = tracker._data["AA"]
	assert entry["history"][-1]["note"] == "new battery"
	# the next cycle starts without a note
	assert entry["note"] == ""


def test_the_note_of_a_finished_cycle_can_be_changed_and_removed(bt, device):
	tracker = bt.usage.UsageTracker()
	tracker.update([device(100)], now=1e6, count=False)
	tracker._data["AA"]["history"] = [_record(1, 4000), _record(2, 5000)]
	tracker.set_note("AA", 2, "firmware updated")
	assert [record.get("note") for record in tracker.get_rows()[0][1]] == [None, "firmware updated"]
	tracker.set_note("AA", 2, "")
	assert tracker.get_rows()[0][1][1]["note"] == ""
	# a cycle that does not exist: nothing happens
	tracker.set_note("AA", 9, "nowhere")
	tracker.set_note("unknown device", None, "nowhere")


def test_a_file_without_notes_is_loaded(bt, device):
	tracker = bt.usage.UsageTracker()
	tracker.update([device(100)], now=1e6, count=False)
	tracker._data["AA"]["history"] = [_record(1, 4000)]
	tracker.set_note("AA", 1, "x")
	tracker.set_note("AA", None, "y")
	data = json.load(open(tracker._path, encoding="utf-8"))
	for entry in data.values():
		entry.pop("note", None)
		for record in entry["history"]:
			record.pop("note", None)
	json.dump(data, open(tracker._path, "w", encoding="utf-8"))
	row = bt.usage.UsageTracker().get_rows()[0]
	assert row[2]["note"] == "" and row[1][0]["note"] == ""


def test_the_notes_are_the_last_column_of_the_cycle_list_and_hidden_until_needed(bt, device):
	tracker = bt.usage.UsageTracker()
	tracker.update([device(100)], now=1e6, count=False)
	tracker._data["AA"]["history"] = [_record(1, 4000, note="used a lot")]
	tracker.set_note("AA", None, "after the update")
	rows = tracker.get_rows()
	blocks = bt.stats._build_usage_cycle_blocks(rows)
	columns = [column for column in bt.stats._cycle_columns() if column[0] != "state"]
	assert columns[-1][1] == "Note"
	assert blocks[0][1].text[-1] == "after the update"
	assert blocks[0][2][0].text[-1] == "used a lot"
	assert len(blocks[0][1].text) == len(columns)
	visible = bt.stats._visible_columns("statsCycleColumns", bt.stats._cycle_columns())
	assert "note" not in visible and "basis" not in visible


class _Dialog:
	"""A fake of the text entry dialog: it records what was asked and answers with the next text."""

	answers: list = []
	asked: list = []

	def __init__(self, parent, question, title, value=""):
		type(self).asked.append((question, title, value))

	def __enter__(self):
		return self

	def __exit__(self, *exc):
		return False

	def ShowModal(self):
		return 1

	def GetValue(self):
		return type(self).answers.pop(0)


class _CycleList:
	def __init__(self, key):
		self.key = key
		self.visible = None

	def focusedKey(self):
		return self.key

	def setVisible(self, ids):
		self.visible = ids


def test_a_note_is_written_from_the_cycle_list(bt, window, monkeypatch):
	window.tracker._data["A1"]["history"] = [_record(1, 4000), _record(2, 5000)]
	window.dialog._reload()
	monkeypatch.setattr(bt.statswindow, "wx", SimpleNamespace(TextEntryDialog=_Dialog, ID_OK=1))
	_Dialog.asked = []
	_Dialog.answers = ["  firmware updated ", "", "on the desk"]
	cycles = window.dialog.cyclesList = _CycleList(("A1", 2))
	window.dialog._editNote(cycles)
	history = {key: history for key, history, current in window.tracker.get_rows()}
	assert history["A1"][1]["note"] == "firmware updated"
	assert window.messages[-1] == "Note saved"
	assert "cycle 2 of Alpha" in _Dialog.asked[0][0] and _Dialog.asked[0][2] == ""
	# the column of the notes is added to the cycle list, once
	assert cycles.visible[-1] == "note" and bt.conf["statsNoteColumnShown"] is True
	assert "note" in bt.conf["statsCycleColumns"].split(",")
	# changing it shows the note, and an empty note removes it
	window.dialog._reload()
	window.dialog._editNote(cycles)
	assert _Dialog.asked[1][2] == "firmware updated"
	history = {key: history for key, history, current in window.tracker.get_rows()}
	assert history["A1"][1]["note"] == "" and window.messages[-1] == "Note removed"
	# the cycle in progress
	cycles.key = ("A1", None)
	window.dialog._reload()
	window.dialog._editNote(cycles)
	assert "cycle in progress of Alpha" in _Dialog.asked[2][0]
	assert window.tracker.get_rows()[0][2]["note"] == "on the desk"


def _two_devices_with_cycles(window):
	for key, seconds in (("A1", [3000, 9000, 1000, 5000]), ("B2", [2000, 8000, 4000])):
		window.tracker._data[key]["history"] = [_record(number, secs) for number, secs in enumerate(seconds, 1)]
	window.dialog._cycleSort = "longest"
	window.dialog._reload()
	return lambda key: [row.key[1] for row in window.dialog._blocksByKey[key][2]]


def test_moving_a_cycle_makes_the_sort_manual_and_keeps_the_order_that_was_shown(bt, window):
	numbers = _two_devices_with_cycles(window)
	assert numbers("A1") == [2, 4, 1, 3] and numbers("B2") == [2, 3, 1]
	window.dialog.cyclesList.key = ("A1", 4)
	window.dialog._moveRow(window.dialog.cyclesList, -1)
	assert window.dialog._cycleSort == "manual" and bt.conf["statsSortCycles"] == "manual"
	assert numbers("A1") == [4, 2, 1, 3]
	# the cycles of the other devices stay as they were shown
	assert numbers("B2") == [2, 3, 1]
	assert window.messages[-1] == "Cycles sorted manually. 1 of 4"
	# once manual, the next moves are announced as before
	window.dialog._moveRow(window.dialog.cyclesList, 1)
	assert numbers("A1") == [2, 4, 1, 3] and window.messages[-1] == "2 of 4"


def test_a_cycle_at_the_end_does_not_change_the_sort(bt, window):
	numbers = _two_devices_with_cycles(window)
	window.dialog.cyclesList.key = ("A1", 2)
	window.dialog._moveRow(window.dialog.cyclesList, -1)
	assert window.beeps and window.dialog._cycleSort == "longest"
	assert numbers("A1") == [2, 4, 1, 3]


def test_choosing_manual_for_the_cycles_keeps_the_order_in_use(bt, window):
	numbers = _two_devices_with_cycles(window)
	window.dialog._setSort("_cycleSort", "statsSortCycles", "manual", "Manual")
	assert window.dialog._cycleSort == "manual"
	assert numbers("A1") == [2, 4, 1, 3] and numbers("B2") == [2, 3, 1]


def test_a_new_cycle_comes_first_in_the_manual_order(bt, window):
	numbers = _two_devices_with_cycles(window)
	window.dialog.cyclesList.key = ("A1", 4)
	window.dialog._moveRow(window.dialog.cyclesList, -1)
	history = window.tracker._data["A1"]["history"]
	history.append(_record(5, 1234, pos=min(record["pos"] for record in history) - 1))
	window.dialog._reload()
	assert numbers("A1")[0] == 5
