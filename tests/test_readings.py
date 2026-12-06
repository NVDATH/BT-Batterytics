"""The data folder, the move of the records file, and the detailed readings of each device."""

import json
import os
from types import SimpleNamespace

import pytest

HOUR = 3600.0


def _lines(tracker, key="AA"):
	path = tracker.readings.path_for(key)
	if not os.path.exists(path):
		return []
	with open(path, encoding="utf-8") as f:
		return [json.loads(line) for line in f.read().splitlines()]


@pytest.fixture()
def tracker(bt):
	bt.conf["recordReadings"] = True
	return bt.usage.UsageTracker()


def test_nothing_is_recorded_by_default(bt, device):
	tracker = bt.usage.UsageTracker()
	tracker.update([device(80)], now=1e6)
	assert _lines(tracker) == []
	assert not os.path.exists(tracker.readings.folder())


def test_a_reading_is_written_when_the_level_or_the_status_changes(bt, device, tracker):
	t = 1e6
	for step, (level, rank) in enumerate([(80, None), (80, None), (79, None), (79, None), (79, 2), (79, 2)]):
		tracker.update([device(level, rank)], now=t + step * 300)
	rows = _lines(tracker)
	assert [(row["l"], row["s"]) for row in rows] == [(80, 0), (79, 0), (79, 2)]
	assert rows[0]["t"] == int(t) and "e" not in rows[0]


def test_a_quiet_period_gets_a_reading_every_half_hour(bt, device, tracker):
	t = 1e6
	for step in range(14):
		tracker.update([device(80)], now=t + step * 300)
	# one at the start, one 30 minutes later, one an hour after the start
	assert [row["t"] for row in _lines(tracker)] == [int(t), int(t + 1800), int(t + 3600)]


def test_the_scan_that_detects_a_recharge_is_marked(bt, device, tracker):
	t = 1e6
	for step, level in enumerate((100, 90, 80, 70, 100)):
		tracker.update([device(level)], now=t + step * 600)
	rows = _lines(tracker)
	assert [row["l"] for row in rows] == [100, 90, 80, 70, 100]
	assert [row.get("e") for row in rows] == [None, None, None, None, "recharge"]


def test_the_readings_are_recorded_even_when_the_time_is_not_counted(bt, device, tracker):
	tracker.update([device(80)], now=1e6, count=False)
	assert len(_lines(tracker)) == 1


def test_a_device_that_is_not_measured_is_not_recorded(bt, device, tracker):
	tracker.update([device(80, key="AA"), device(70, key="BB", name="Other")], now=1e6)
	tracker.set_ignored("BB", True)
	tracker.update([device(79, key="AA"), device(60, key="BB", name="Other")], now=1e6 + 300)
	assert [row["l"] for row in _lines(tracker, "AA")] == [80, 79]
	assert [row["l"] for row in _lines(tracker, "BB")] == [70]


def test_each_device_has_its_own_file_named_after_it(bt, device, tracker):
	tracker.update([device(80, key="AA"), device(50, key="0123456789ab", name="Other")], now=1e6)
	assert sorted(os.listdir(tracker.readings.folder())) == ["Buds.jsonl", "Other.jsonl"]
	assert [row["l"] for row in _lines(tracker, "AA")] == [80]
	assert [row["l"] for row in _lines(tracker, "0123456789ab")] == [50]


def test_two_devices_with_the_same_name_get_two_files(bt, device, tracker):
	tracker.update([device(80, key="AA"), device(50, key="BB"), device(40, key="CC", name="buds")], now=1e6)
	assert sorted(os.listdir(tracker.readings.folder())) == ["Buds (2).jsonl", "Buds.jsonl", "buds (3).jsonl"]
	assert [row["l"] for row in _lines(tracker, "AA")] == [80]
	assert [row["l"] for row in _lines(tracker, "BB")] == [50]


def test_characters_that_a_file_name_cannot_have_are_left_out(bt, device, tracker):
	from btBatterytics import readings

	stem = readings._safe_stem
	assert stem('My: <Buds>?  "Pro"') == "My Buds Pro"
	assert stem("a/b\\c") == "abc"
	assert stem("  ..  ") == "device" and stem("") == "device" and stem(None) == "device"
	assert stem("NUL") == "NUL_" and stem("Con.x") == "Con.x_"
	assert len(stem("x" * 300)) == 80
	tracker.update([device(80, name='Rose: "new"')], now=1e6)
	assert os.listdir(tracker.readings.folder()) == ["Rose new.jsonl"]


def test_the_file_follows_the_name_the_user_gave_the_device(bt, device, tracker):
	t = 1e6
	tracker.update([device(80)], now=t)
	tracker.update([device(70)], now=t + 300)
	tracker.set_alias("AA", "Rose")
	tracker.update([device(60)], now=t + 600)
	assert os.listdir(tracker.readings.folder()) == ["Rose.jsonl"]
	assert [row["l"] for row in _lines(tracker)] == [80, 70, 60]
	# back to the name Windows gave
	tracker.set_alias("AA", "")
	tracker.update([device(50)], now=t + 900)
	assert os.listdir(tracker.readings.folder()) == ["Buds.jsonl"]
	assert [row["l"] for row in _lines(tracker)] == [80, 70, 60, 50]


def test_the_file_of_a_device_is_found_again_after_a_restart(bt, device, tracker):
	tracker.update([device(80)], now=1e6)
	tracker.set_alias("AA", "Rose")
	tracker.update([device(70)], now=1e6 + 300)
	data = json.load(open(tracker._path, encoding="utf-8"))
	assert data["AA"]["readings_file"] == "Rose.jsonl"
	fresh = bt.usage.UsageTracker()
	fresh.update([device(60)], now=1e6 + 600)
	assert os.listdir(fresh.readings.folder()) == ["Rose.jsonl"]
	assert [row["l"] for row in _lines(fresh)] == [80, 70, 60]


def test_a_file_that_cannot_be_renamed_stays_and_is_not_tried_again(bt, device, tracker, monkeypatch):
	tracker.update([device(80)], now=1e6)
	tracker.set_alias("AA", "Rose")
	calls = []
	real_replace = os.replace

	def refuse(source, target):
		# only the readings files are locked, the records file can still be saved
		if not str(target).endswith(".jsonl"):
			return real_replace(source, target)
		calls.append(target)
		raise PermissionError("in use")

	monkeypatch.setattr(os, "replace", refuse)
	tracker.update([device(70)], now=1e6 + 300)
	tracker.update([device(60)], now=1e6 + 600)
	monkeypatch.undo()
	assert len(calls) == 1
	assert os.listdir(tracker.readings.folder()) == ["Buds.jsonl"]
	assert [row["l"] for row in _lines(tracker)] == [80, 70, 60]


def test_a_file_named_after_the_address_by_the_first_version_is_renamed(bt, device, tracker):
	old = os.path.join(tracker.readings.folder(), "0123456789AB.jsonl")
	os.makedirs(tracker.readings.folder())
	with open(old, "w", encoding="utf-8") as f:
		f.write(json.dumps({"t": 1, "l": 99, "s": 0}) + "\n")
	tracker.update([device(80, key="0123456789ab", name="Rose")], now=1e6)
	assert os.listdir(tracker.readings.folder()) == ["Rose.jsonl"]
	assert [row["l"] for row in _lines(tracker, "0123456789ab")] == [99, 80]


def test_a_device_never_seen_before_that_is_disconnected_is_not_recorded(bt, device, tracker):
	tracker.update([device(80, bt.bluetooth.CONNECTION_DISCONNECTED)], now=1e6)
	assert not os.path.exists(tracker.readings.folder())


def test_an_unfinished_last_line_does_not_break_the_next_reading(bt, device, tracker):
	# no limit of days, so that the clean-up does not remove the damaged line
	bt.conf["readingsMaxDays"] = 0
	tracker.update([device(80)], now=1e6)
	with open(tracker.readings.path_for("AA"), "a", encoding="utf-8") as f:
		f.write('{"t":1')
	fresh = bt.usage.UsageTracker()
	fresh.update([device(70)], now=1e6 + 300)
	with open(fresh.readings.path_for("AA"), encoding="utf-8") as f:
		lines = f.read().splitlines()
	assert [json.loads(lines[0])["l"], lines[1], json.loads(lines[2])["l"]] == [80, '{"t":1', 70]


def test_old_readings_are_deleted_by_the_limit_of_the_settings(bt, device, tracker):
	bt.conf["readingsMaxDays"] = 10
	now = 100 * 86400.0
	path = tracker.readings.path_for("AA")
	os.makedirs(os.path.dirname(path))
	with open(path, "w", encoding="utf-8") as f:
		for day, level in ((10, 90), (85, 80), (95, 70)):
			f.write(json.dumps({"t": int(day * 86400), "l": level, "s": 0}) + "\n")
		f.write("damaged\n")
	old_only = tracker.readings.path_for("BB")
	with open(old_only, "w", encoding="utf-8") as f:
		f.write(json.dumps({"t": 86400, "l": 50, "s": 0}) + "\n")
	tracker.readings.prune(now)
	assert [row["l"] for row in _lines(tracker)] == [70]
	assert not os.path.exists(old_only)
	# 0 keeps everything
	bt.conf["readingsMaxDays"] = 0
	tracker.readings.prune(now + 1000 * 86400)
	assert [row["l"] for row in _lines(tracker)] == [70]


def test_the_old_readings_are_deleted_once_a_day_while_recording(bt, device, tracker):
	bt.conf["readingsMaxDays"] = 1
	path = tracker.readings.path_for("AA")
	os.makedirs(os.path.dirname(path))
	with open(path, "w", encoding="utf-8") as f:
		f.write(json.dumps({"t": 1000, "l": 99, "s": 0}) + "\n")
	tracker.update([device(80)], now=1e6)
	assert [row["l"] for row in _lines(tracker)] == [80]


def test_deleting_a_device_deletes_its_readings(bt, device, tracker):
	tracker.update([device(80)], now=1e6)
	assert os.path.exists(tracker.readings.path_for("AA"))
	tracker.delete_device("AA")
	assert not os.path.exists(tracker.readings.path_for("AA"))
	# a device with no file is no problem
	tracker.delete_device("AA")


def test_the_size_of_the_readings(bt, device, tracker):
	assert tracker.readings.total_size() == 0
	tracker.update([device(80)], now=1e6)
	assert tracker.readings.total_size() == os.path.getsize(tracker.readings.path_for("AA")) > 0


def test_the_records_file_is_in_the_data_folder(bt, device):
	tracker = bt.usage.UsageTracker()
	tracker.update([device(80)], now=1e6, count=False)
	assert tracker._path == str(bt.folder / "btBatterytics" / "usage.json")
	assert os.path.exists(tracker._path)
	assert not os.path.exists(bt.folder / "btBatterytics_usage.json")


def test_the_records_file_of_the_first_release_is_moved(bt, device):
	old = bt.folder / "btBatterytics_usage.json"
	old.write_text(json.dumps({"AA": {"name": "Buds", "history": [{"end": 1.0, "secs": 4000.0, "from": 100, "to": 40}]}}))
	tracker = bt.usage.UsageTracker()
	assert not old.exists()
	assert os.path.exists(tracker._path)
	row = tracker.get_rows()[0]
	assert row[0] == "AA" and row[1][0]["secs"] == 4000.0
	# the next start finds the file where it is now
	assert bt.usage.UsageTracker().get_rows()[0][0] == "AA"


def test_the_file_of_the_former_name_is_copied_and_left_as_it_is(bt):
	legacy = bt.folder / "blueToothBatteryReport_usage.json"
	legacy.write_text(json.dumps({"AA": {"name": "Buds", "history": []}}))
	tracker = bt.usage.UsageTracker()
	assert legacy.exists() and tracker.get_rows()[0][0] == "AA"
	assert os.path.exists(tracker._path)


def test_a_file_in_the_data_folder_is_not_replaced_by_an_old_one(bt):
	folder = bt.folder / "btBatterytics"
	folder.mkdir()
	(folder / "usage.json").write_text(json.dumps({"NEW": {"name": "New", "history": []}}))
	(bt.folder / "btBatterytics_usage.json").write_text(json.dumps({"OLD": {"name": "Old", "history": []}}))
	tracker = bt.usage.UsageTracker()
	assert [row[0] for row in tracker.get_rows()] == ["NEW"]
	assert (bt.folder / "btBatterytics_usage.json").exists()


def test_a_damaged_line_is_dropped_by_the_clean_up(bt, device, tracker):
	tracker.update([device(80)], now=1e6)
	with open(tracker.readings.path_for("AA"), "a", encoding="utf-8") as f:
		f.write("damaged\n")
	tracker.readings.prune(1e6 + 60)
	assert [row["l"] for row in _lines(tracker)] == [80]
