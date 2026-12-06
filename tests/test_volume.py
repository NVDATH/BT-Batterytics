"""The volume of the audio output of the devices: reading it, recording it, the average of a cycle, the report."""

import enum
import json
import os
import sys
import types
from types import SimpleNamespace

import pytest


def _audio():
	from btBatterytics import audio

	return audio


@pytest.fixture(autouse=True)
def _no_cached_volumes(monkeypatch):
	"""The volumes read last and the names of the outputs are kept by the module: each test starts without them."""
	monkeypatch.setattr(_audio(), "_cache", None)
	monkeypatch.setattr(_audio(), "_name_cache", {})


# ---- matching the audio endpoints of Windows with the Bluetooth devices


def test_an_endpoint_belongs_to_the_device_with_the_longest_name_that_fits(bt):
	match = _audio().match_endpoints
	endpoints = ["Speakers (Realtek)", "Headphones (Rose Pro Stereo)", "Headphones (rose stereo)"]
	assert match({"A": "Rose", "B": "Rose Pro"}, endpoints) == {"B": [1], "A": [2]}
	assert match({"A": "Rose"}, ["Speakers (Realtek)"]) == {}


def test_devices_with_the_same_name_get_no_endpoint(bt):
	assert _audio().match_endpoints({"A": "Buds", "B": " buds "}, ["Headphones (Buds)"]) == {}
	assert _audio().match_endpoints({"A": ""}, ["Headphones ()"]) == {}


# ---- reading the volumes (pycaw is replaced by a fake)


class _Volume:
	def __init__(self, level, muted):
		self.level, self.muted = level, muted

	def GetMasterVolumeLevelScalar(self):
		return self.level

	def GetMute(self):
		return 1 if self.muted else 0


def _endpoint(name, level=0.5, muted=False, active=True, flow=0, id=None):
	return SimpleNamespace(
		id=id or name,
		state="active" if active else "unplugged",
		FriendlyName=name,
		EndpointVolume=_Volume(level, muted),
		flow=flow,
	)


_FRIENDLY_KEY = "{a45c254e-df1c-4efd-8020-67d146a850e0} 14"
_OTHER_KEYS = ["{11111111-2222-3333-4444-555555555555} 5", "{a45c254e-df1c-4efd-8020-67d146a850e0} 2"]


class _Key:
	def __init__(self, text):
		self.text = text

	def __str__(self):
		return self.text


class _Value:
	def __init__(self, text):
		self.text = text

	def GetValue(self):
		return self.text

	def clear(self):
		pass


class _Store:
	"""The properties of an endpoint: listing the keys is cheap, reading a value is what costs."""

	def __init__(self, endpoint, calls):
		self.endpoint, self.calls = endpoint, calls

	def GetCount(self):
		return 3

	def GetAt(self, index):
		return _Key([_OTHER_KEYS[0], _OTHER_KEYS[1], _FRIENDLY_KEY][index])

	def GetValue(self, key):
		self.calls.append(("GetValue", str(key)))
		return _Value(self.endpoint.FriendlyName if str(key) == _FRIENDLY_KEY else "description")


class _Device:
	def __init__(self, endpoint, calls, readable):
		self.endpoint, self.calls, self.readable = endpoint, calls, readable

	def GetId(self):
		return self.endpoint.id

	def OpenPropertyStore(self, flag):
		return _Store(self.endpoint, self.calls) if self.readable else None

	def Activate(self, iid, context, params):
		self.calls.append(("Activate", self.endpoint.id))
		return SimpleNamespace(QueryInterface=lambda interface: self.endpoint.EndpointVolume)


class _Collection:
	def __init__(self, devices):
		self.devices = devices

	def GetCount(self):
		return len(self.devices)

	def Item(self, index):
		return self.devices[index]


@pytest.fixture()
def fake_pycaw(monkeypatch):
	"""Replaces pycaw and comtypes. Call it with the endpoints and the id of the default one."""
	calls = []

	def install(endpoints, default=None, fail=False, new_api=False, enums=True, fast=False, names_readable=True, enumerator_fails=False):
		"""new_api: GetAllDevices takes (data flow, device state) as in the newer pycaw, else it takes nothing.

		fast: the enumerator and the COM objects that the fast way uses are there. names_readable: the property
		stores give the names. enumerator_fails: listing the endpoints of the enumerator raises.
		"""
		state = SimpleNamespace(Active="active")
		by_id = {endpoint.id: endpoint for endpoint in endpoints}
		calls.clear()

		def get_all(*args):
			calls.append(("GetAllDevices", args))
			if fail:
				raise OSError("no audio")
			if args:
				if not new_api:
					raise TypeError("GetAllDevices() takes 0 positional arguments")
				flow, wanted = args
				return [e for e in endpoints if e.flow == flow and (wanted != 1 or e.state == "active")]
			return list(endpoints)

		def flow_of(device_id, output=0):
			calls.append(("GetEndpointDataFlow", device_id))
			return by_id[device_id].flow

		def devices_of(flow, wanted):
			if enumerator_fails:
				raise OSError("no enumerator")
			return _Collection(
				[
					_Device(e, calls, names_readable)
					for e in endpoints
					if e.flow == flow and (wanted != 1 or e.state == "active")
				],
			)

		def default_device(flow, role):
			calls.append(("GetDefaultAudioEndpoint", flow, role))
			return _Device(by_id[default], calls, names_readable)

		utils = types.ModuleType("pycaw.utils")
		utils.AudioUtilities = SimpleNamespace(
			GetAllDevices=get_all,
			GetSpeakers=lambda: by_id.get(default),
			GetEndpointDataFlow=flow_of,
		)
		if fast:
			utils.AudioUtilities.GetDeviceEnumerator = lambda: SimpleNamespace(
				EnumAudioEndpoints=devices_of,
				GetDefaultAudioEndpoint=default_device,
			)
		constants = types.ModuleType("pycaw.constants")
		constants.AudioDeviceState = state
		if enums:
			constants.EDataFlow = enum.Enum("EDataFlow", {"eRender": 0, "eCapture": 1, "eAll": 2})
			constants.DEVICE_STATE = enum.Enum("DEVICE_STATE", {"ACTIVE": 1, "MASK_ALL": 15})
			constants.STGM = enum.Enum("STGM", {"STGM_READ": 0})
			constants.ERole = enum.Enum("ERole", {"eConsole": 0, "eMultimedia": 1, "eCommunications": 2})
		package = types.ModuleType("pycaw")
		api = types.ModuleType("pycaw.api")
		endpoint_volume = types.ModuleType("pycaw.api.endpointvolume")
		endpoint_volume.IAudioEndpointVolume = SimpleNamespace(_iid_="iid")
		comtypes = types.ModuleType("comtypes")
		comtypes.COINIT_MULTITHREADED = 0
		comtypes.CLSCTX_ALL = 23
		comtypes.CoInitializeEx = lambda flags=None: calls.append("init")
		comtypes.CoUninitialize = lambda: calls.append("uninit")
		for name, module in (
			("pycaw", package),
			("pycaw.utils", utils),
			("pycaw.constants", constants),
			("pycaw.api", api),
			("pycaw.api.endpointvolume", endpoint_volume),
			("comtypes", comtypes),
		):
			monkeypatch.setitem(sys.modules, name, module)
		return calls

	return install


def test_the_volume_of_the_active_output_of_a_device_is_read(bt, fake_pycaw):
	calls = fake_pycaw(
		[
			_endpoint("Speakers (Realtek)", 0.9),
			_endpoint("Headphones (Rose Stereo)", 0.454),
			# its microphone, an unplugged output, and the output of another device are not used
			_endpoint("Microphone (Rose Hands-Free)", 0.1, flow=1),
			_endpoint("Headphones (Old Buds)", 0.3, active=False),
		],
	)
	volumes = _audio().read_device_volumes([("R", "Rose"), ("O", "Old Buds"), ("K", "Keyboard")])
	assert volumes == {"R": (45, False)}
	# COM is started and closed once, in this thread
	assert [call for call in calls if isinstance(call, str)] == ["init", "uninit"]


def test_a_muted_output_is_marked_and_the_default_output_is_preferred(bt, fake_pycaw):
	fake_pycaw(
		[
			_endpoint("Headset (Rose Hands-Free)", 0.2, id="calls"),
			_endpoint("Headphones (Rose Stereo)", 0.8, muted=True, id="music"),
		],
		default="music",
	)
	assert _audio().read_device_volumes([("R", "Rose")]) == {"R": (80, True)}


def test_nothing_is_raised_when_the_volumes_cannot_be_read(bt, fake_pycaw):
	fake_pycaw([], fail=True)
	assert _audio().read_device_volumes([("R", "Rose")]) == {}
	# pycaw is not there at all
	for name in ("pycaw", "pycaw.utils", "pycaw.constants"):
		sys.modules[name] = None
	assert _audio().read_device_volumes([("R", "Rose")]) == {}
	assert _audio().read_device_volumes([]) == {}


def test_the_scan_adds_the_volumes_to_the_devices(bt, device, monkeypatch):
	asked = []

	ages = []

	def fake_read(devices, max_age=0.0):
		asked.extend(devices)
		ages.append(max_age)
		return {"AA": (45, True)}

	monkeypatch.setattr(bt.bluetooth, "read_device_volumes", fake_read)
	scanned = bt.bluetooth._add_volumes(
		[device(80, key="AA"), device(70, key="BB", name="Other"), device(60, bt.bluetooth.CONNECTION_DISCONNECTED, key="CC", name="Gone")],
		30.0,
	)
	assert ages == [30.0]
	# a disconnected device is not asked about
	assert [key for key, name in asked] == ["AA", "BB"]
	assert [(d.volume, d.muted) for d in scanned] == [(45, True), (None, False), (None, False)]
	assert device(80).volume is None and device(80).muted is False


# ---- the speed of reading the volumes


def _outputs_and_inputs():
	return [
		_endpoint("Speakers (Realtek)", 0.9),
		_endpoint("Headphones (Rose Stereo)", 0.4),
		_endpoint("Microphone (Rose Hands-Free)", 0.1, flow=1),
		_endpoint("Microphone (Realtek)", 0.2, flow=1, active=False),
	]


def test_the_newer_pycaw_is_asked_for_the_active_outputs_only(bt, fake_pycaw):
	calls = fake_pycaw(_outputs_and_inputs(), new_api=True)
	assert _audio().read_device_volumes([("R", "Rose")]) == {"R": (40, False)}
	asked = [call for call in calls if call[0] == "GetAllDevices"]
	# one call, for the outputs (0) that are active (1): nothing else is listed, and nothing has to be checked
	assert asked == [("GetAllDevices", (0, 1))]
	assert [call for call in calls if call[0] == "GetEndpointDataFlow"] == []


@pytest.mark.parametrize("enums", [True, False])
def test_the_older_pycaw_lists_everything_and_the_add_on_filters(bt, fake_pycaw, enums):
	# with the enums, the older pycaw refuses the parameters (TypeError); without them they cannot be imported
	calls = fake_pycaw(_outputs_and_inputs(), new_api=False, enums=enums)
	assert _audio().read_device_volumes([("R", "Rose")]) == {"R": (40, False)}
	assert ("GetAllDevices", ()) in calls
	# the inputs are told from the outputs one by one
	assert [call for call in calls if call[0] == "GetEndpointDataFlow"]


def test_the_fast_way_reads_the_name_of_each_output_and_the_volume_of_the_matches_only(bt, fake_pycaw):
	calls = fake_pycaw(_outputs_and_inputs(), new_api=True, fast=True)
	assert _audio().read_device_volumes([("R", "Rose"), ("K", "Keyboard")]) == {"R": (40, False)}
	# pycaw's own list, which reads every property of every endpoint, is not used
	assert not [call for call in calls if call[0] in ("GetAllDevices", "GetEndpointDataFlow")]
	# the name is the only value read, for each of the two active outputs, and the volume is opened for Rose only
	assert [call for call in calls if call[0] == "GetValue"] == [("GetValue", _FRIENDLY_KEY)] * 2
	assert [call for call in calls if call[0] == "Activate"] == [("Activate", "Headphones (Rose Stereo)")]
	# one output matches: no need to ask which one is the default
	assert not [call for call in calls if call[0] == "GetDefaultAudioEndpoint"]
	assert [call for call in calls if isinstance(call, str)] == ["init", "uninit"]


def test_the_name_of_an_output_is_read_once_and_kept_for_a_while(bt, fake_pycaw):
	calls = fake_pycaw(_outputs_and_inputs(), new_api=True, fast=True)
	audio = _audio()
	values = lambda: len([call for call in calls if call[0] == "GetValue"])  # noqa: E731
	assert audio.read_device_volumes([("R", "Rose")]) == {"R": (40, False)}
	assert values() == 2
	# the volume is read again every time, the names are not
	for _ in range(3):
		assert audio.read_device_volumes([("R", "Rose")]) == {"R": (40, False)}
	assert values() == 2
	# after the time they are kept, they are read again
	audio._name_cache = {key: (when - 700, name) for key, (when, name) in audio._name_cache.items()}
	audio.read_device_volumes([("R", "Rose")])
	assert values() == 4


def test_a_name_that_could_not_be_read_is_not_kept(bt, fake_pycaw):
	fake_pycaw(_outputs_and_inputs(), new_api=True, fast=True, names_readable=False)
	_audio().read_device_volumes([("R", "Rose")])
	assert _audio()._name_cache == {}


def test_the_garbage_is_not_collected_in_full_for_each_reading(bt, fake_pycaw, monkeypatch):
	fake_pycaw(_outputs_and_inputs(), new_api=True, fast=True)
	collections = []
	monkeypatch.setattr(_audio().gc, "collect", lambda *args: collections.append(args) or 0)
	_audio().read_device_volumes([("R", "Rose")])
	# only the young generations: a full collection looks at every object of NVDA and takes 60 to 150 ms there
	assert collections == [(1,)]


def test_the_fast_way_prefers_the_default_output_when_two_match(bt, fake_pycaw):
	calls = fake_pycaw(
		[
			_endpoint("Headset (Rose Hands-Free)", 0.2, id="calls"),
			_endpoint("Headphones (Rose Stereo)", 0.8, muted=True, id="music"),
		],
		default="music",
		fast=True,
	)
	assert _audio().read_device_volumes([("R", "Rose")]) == {"R": (80, True)}
	assert [call for call in calls if call[0] == "GetDefaultAudioEndpoint"] == [("GetDefaultAudioEndpoint", 0, 1)]
	assert [call for call in calls if call[0] == "Activate"] == [("Activate", "music")]


@pytest.mark.parametrize("trouble", ["names", "enumerator"])
def test_when_the_fast_way_does_not_work_the_list_of_pycaw_is_used(bt, fake_pycaw, trouble):
	calls = fake_pycaw(
		_outputs_and_inputs(),
		new_api=True,
		fast=True,
		names_readable=trouble != "names",
		enumerator_fails=trouble == "enumerator",
	)
	# with the names, the standard way reads them from the endpoints of pycaw
	assert _audio().read_device_volumes([("R", "Rose")]) == {"R": (40, False)}
	assert ("GetAllDevices", (0, 1)) in calls


def test_the_volumes_read_last_are_used_when_they_are_young_enough(bt, fake_pycaw):
	calls = fake_pycaw(_outputs_and_inputs(), new_api=True)
	audio = _audio()
	devices = [("R", "Rose"), ("K", "Keyboard")]
	listed = lambda: len([call for call in calls if call[0] == "GetAllDevices"])  # noqa: E731
	assert audio.read_device_volumes(devices) == {"R": (40, False)}
	assert listed() == 1
	# no age asked: always read again
	audio.read_device_volumes(devices)
	assert listed() == 2
	# an age asked: the last reading is used, also for fewer devices
	assert audio.read_device_volumes(devices, max_age=60) == {"R": (40, False)}
	assert audio.read_device_volumes([("R", "Rose")], max_age=60) == {"R": (40, False)}
	assert audio.read_device_volumes([("K", "Keyboard")], max_age=60) == {}
	assert listed() == 2
	# a device that was not asked about in the last reading: read again
	audio.read_device_volumes(devices + [("N", "New")], max_age=60)
	assert listed() == 3
	# too old
	audio._cache = (audio._cache[0] - 120, audio._cache[1], audio._cache[2])
	audio.read_device_volumes(devices + [("N", "New")], max_age=60)
	assert listed() == 4


def test_a_failed_reading_is_not_kept_for_the_next_scan(bt, fake_pycaw):
	fake_pycaw([], fail=True)
	assert _audio().read_device_volumes([("R", "Rose")], max_age=60) == {}
	assert _audio()._cache is None


# ---- the detailed readings


def _lines(tracker, key="AA"):
	with open(tracker.readings.path_for(key), encoding="utf-8") as f:
		return [json.loads(line) for line in f.read().splitlines()]


def test_the_volume_is_recorded_and_a_change_of_volume_gives_a_line(bt, device):
	bt.conf["recordReadings"] = True
	tracker = bt.usage.UsageTracker()
	t = 1e6
	steps = [(None, False), (40, False), (40, False), (55, False), (55, True), (None, False)]
	for step, (volume, muted) in enumerate(steps):
		tracker.update([device(80)._replace(volume=volume, muted=muted)], now=t + step * 300)
	rows = _lines(tracker)
	assert [(row.get("v"), row.get("m")) for row in rows] == [(None, None), (40, None), (55, None), (55, 1), (None, None)]
	assert all(row["l"] == 80 for row in rows)


# ---- the average volume of a cycle


def _cycle(bt, device, volumes, muted=()):
	"""One cycle of the device, one reading every 10 minutes, then a recharge."""
	tracker = bt.usage.UsageTracker()
	t = 1_000_000.0
	levels = list(range(100, 100 - 10 * len(volumes), -10))
	for step, (level, volume) in enumerate(zip(levels, volumes)):
		tracker.update([device(level)._replace(volume=volume, muted=step in muted)], now=t + step * 600)
	return tracker, t + len(volumes) * 600


def test_the_average_volume_of_a_cycle_is_kept_when_the_cycle_finishes(bt, device):
	tracker, t = _cycle(bt, device, [40, 40, 60, 60, 60, 60, 50])
	row = tracker.get_rows()[0]
	# the cycle in progress: seven readings, six intervals counted (40, 60, 60, 60, 60, 50)
	assert row[2]["vol"] == 55
	tracker.update([device(100)._replace(volume=50)], now=t)
	record = tracker.get_rows()[0][1][-1]
	assert record["vol"] is not None and 50 <= record["vol"] <= 60
	# the next cycle starts empty
	assert tracker.get_rows()[0][2]["vol"] is None


def test_a_muted_device_counts_as_silent(bt, device):
	tracker, t = _cycle(bt, device, [60] * 7, muted={1, 2, 3, 4, 5, 6})
	assert tracker.get_rows()[0][2]["vol"] == 0


def test_a_cycle_with_the_volume_for_less_than_half_of_its_time_has_no_average(bt, device):
	tracker = bt.usage.UsageTracker()
	t = 1_000_000.0
	for step, level in enumerate((100, 90, 80, 70, 60, 50, 40)):
		volume = 50 if step >= 5 else None
		tracker.update([device(level)._replace(volume=volume)], now=t + step * 600)
	assert tracker.get_rows()[0][2]["vol"] is None


def test_a_device_that_counts_elapsed_time_has_no_average_volume(bt, device):
	tracker = bt.usage.UsageTracker()
	t = 1_000_000.0
	tracker.update([device(100)], now=t)
	tracker.set_elapsed("AA", True)
	for step, level in enumerate((90, 80, 70), start=1):
		tracker.update([device(level)._replace(volume=50)], now=t + step * 600)
	assert tracker.get_rows()[0][2]["vol"] is None


def test_a_file_without_volumes_is_loaded(bt, device):
	tracker = bt.usage.UsageTracker()
	tracker.update([device(100)], now=1e6, count=False)
	tracker._data["AA"]["history"] = [{"end": 1.0, "secs": 4000.0, "from": 100, "to": 40, "pos": 0.0, "elapsed": False}]
	tracker._save()
	data = json.load(open(tracker._path, encoding="utf-8"))
	for entry in data.values():
		entry.pop("vol_sum", None)
		entry.pop("vol_secs", None)
	json.dump(data, open(tracker._path, "w", encoding="utf-8"))
	row = bt.usage.UsageTracker().get_rows()[0]
	assert row[1][0]["vol"] is None and row[2]["vol"] is None
	# the lists can be built from it, and the next scans count the volume
	bt.stats._build_usage_cycle_blocks([row])
	fresh = bt.usage.UsageTracker()
	fresh.update([device(100)._replace(volume=30)], now=2e6)
	fresh.update([device(90)._replace(volume=30)], now=2e6 + 600)
	assert fresh._data["AA"]["vol_secs"] == 600


# ---- the statistics


def test_the_volume_is_a_column_of_the_cycle_list_and_of_its_exports(bt, device):
	tracker, t = _cycle(bt, device, [40, 40, 60, 60, 60, 60, 50])
	tracker._data["AA"]["history"] = [
		{"end": 1.0, "secs": 4000.0, "from": 100, "to": 40, "pos": 0.0, "elapsed": False, "vol": 35},
		{"end": 2.0, "secs": 5000.0, "from": 100, "to": 40, "pos": -1.0, "elapsed": False},
	]
	rows = tracker.get_rows()
	blocks = bt.stats._build_usage_cycle_blocks(rows)
	labels = [column[1] for column in bt.stats._cycle_columns() if column[0] != "state"]
	assert "Volume (avg)" in labels
	current = dict(zip(labels, blocks[0][1].text))
	assert current["Volume (avg)"] == "55%"
	finished = {number: dict(zip(labels, row.text)) for row, number in zip(blocks[0][2], (2, 1))}
	assert finished[1]["Volume (avg)"] == "35%" and finished[2]["Volume (avg)"] == ""
	headers = bt.stats._cycle_detail_headers()
	assert list(headers[-3:]) == ["Average volume (%)", "Lowest volume (%)", "Highest volume (%)"]
	# average, lowest, highest: the intervals counted had the volumes 40, 60, 60, 60, 60 and 50
	assert blocks[0][1].detail[-3:] == (55, 40, 60)
	assert blocks[0][2][1].detail[-3:] == (35, None, None) and blocks[0][2][0].detail[-3:] == (None, None, None)
	for row in (blocks[0][1], *blocks[0][2]):
		assert len(row.detail) == len(headers) and len(row.text) == len(labels)
	# the note is still the last column
	assert labels[-1] == "Note"


# ---- the report


@pytest.fixture()
def plugin(bt):
	instance = bt.package.GlobalPlugin()
	instance._usage_tracker = bt.usage.UsageTracker()
	return instance


def test_the_report_says_the_volume_only_when_asked(bt, device, plugin):
	assert bt.conf["reportVolume"] is False
	results = [device(80)._replace(volume=45)]
	assert plugin._format_report(results, {0}) == "Buds battery 80%"
	bt.conf["reportVolume"] = True
	assert plugin._format_report(results, {0}) == "Buds battery 80%, volume 45%"
	assert plugin._format_report([device(80)._replace(volume=45, muted=True)], {0}) == "Buds battery 80%, volume muted"
	# a device with no audio output has no volume to say
	assert plugin._format_report([device(80)], {0}) == "Buds battery 80%"


def test_the_summary_has_the_average_volume_of_the_finished_cycles(bt, device):
	tracker = bt.usage.UsageTracker()
	tracker.update([device(100)], now=1e6, count=False)
	records = [(3000.0, 30), (6000.0, 60), (4000.0, None)]
	tracker._data["AA"]["history"] = [
		{"end": float(n), "secs": secs, "from": 100, "to": 40, "pos": -float(n), "elapsed": False, "vol": vol}
		for n, (secs, vol) in enumerate(records, 1)
	]
	rows = tracker.get_rows()
	summary = bt.stats._build_usage_summary_rows(rows)[0]
	labels = [column[1] for column in bt.stats._summary_columns()]
	# (30 * 3000 + 60 * 6000) / 9000: the cycle without a volume is left out
	assert dict(zip(labels, summary.text))["Volume (avg)"] == "50%"
	assert summary.detail[-1] == 50
	assert bt.stats._summary_detail_headers()[-1] == "Average volume (%)"
	assert len(summary.text) == len(labels) and len(summary.detail) == len(bt.stats._summary_detail_headers())
	# no cycle with a volume: an empty cell
	tracker._data["AA"]["history"] = [{"end": 1.0, "secs": 4000.0, "from": 100, "to": 40, "pos": 0.0, "elapsed": False}]
	summary = bt.stats._build_usage_summary_rows(tracker.get_rows())[0]
	assert dict(zip(labels, summary.text))["Volume (avg)"] == "" and summary.detail[-1] is None


# ---- the lowest and the highest volume of a cycle (only in the detailed values)


def test_the_lowest_and_highest_volume_go_into_the_finished_cycle(bt, device):
	tracker, t = _cycle(bt, device, [40, 40, 60, 90, 60, 60, 50])
	assert (tracker.get_rows()[0][2]["vol_min"], tracker.get_rows()[0][2]["vol_max"]) == (40, 90)
	tracker.update([device(100)._replace(volume=50)], now=t)
	record = tracker.get_rows()[0][1][-1]
	assert (record["vol_min"], record["vol_max"]) == (40, 90)
	# the next cycle starts empty
	current = tracker.get_rows()[0][2]
	assert (current["vol_min"], current["vol_max"]) == (None, None)


def test_muted_time_is_left_out_of_the_lowest_and_highest_volume(bt, device):
	tracker, t = _cycle(bt, device, [10, 80, 30, 30, 30, 30, 30], muted={1})
	current = tracker.get_rows()[0][2]
	assert (current["vol_min"], current["vol_max"]) == (30, 30)
	# always muted: an average of 0, and no range
	tracker, t = _cycle(bt, device, [60] * 7, muted={1, 2, 3, 4, 5, 6})
	current = tracker.get_rows()[0][2]
	assert current["vol"] == 0 and (current["vol_min"], current["vol_max"]) == (None, None)


def test_no_range_when_the_volume_is_known_for_less_than_half_of_the_cycle(bt, device):
	tracker = bt.usage.UsageTracker()
	t = 1_000_000.0
	for step, level in enumerate((100, 90, 80, 70, 60, 50, 40)):
		tracker.update([device(level)._replace(volume=50 if step >= 5 else None)], now=t + step * 600)
	current = tracker.get_rows()[0][2]
	assert (current["vol"], current["vol_min"], current["vol_max"]) == (None, None, None)


def test_restarting_the_cycle_restarts_the_volume_range(bt, device):
	tracker, t = _cycle(bt, device, [40, 40, 60, 90, 60, 60, 50])
	tracker.reset_current("AA")
	current = tracker.get_rows()[0][2]
	assert (current["vol"], current["vol_min"], current["vol_max"]) == (None, None, None)


def test_the_report_reads_the_volume_again_only_when_it_says_it(bt, device, plugin, monkeypatch):
	asked = []

	lists = []

	def fake_collect(volume_max_age=0.0, nodes_max_age=0.0):
		asked.append(volume_max_age)
		lists.append(nodes_max_age)
		return [device(80)]

	monkeypatch.setattr(bt.package, "collect_bluetooth_battery", fake_collect)
	interval = bt.conf["monitorMinutes"] * 60
	# the volume is not said: the volume that the last check read is good enough, for as long as a check lasts
	plugin._handle_scan_action(0)
	assert asked == [interval]
	# the volume is said: it is read again
	bt.conf["reportVolume"] = True
	plugin._handle_scan_action(0)
	assert asked[-1] == 0.0
	# the list of the devices of Windows made by the checks is used by the report, said or not
	assert lists == [interval, interval]


def test_the_checks_every_few_seconds_use_what_was_read_last(bt, device, plugin, monkeypatch):
	asked = []

	def fake_collect(**kwargs):
		asked.append(kwargs)
		return [device(80)]

	monkeypatch.setattr(bt.package, "collect_bluetooth_battery", fake_collect)
	interval = bt.conf["monitorMinutes"] * 60
	plugin._last_slow_check = float("-inf")
	plugin._monitor_scan()
	plugin._monitor_scan()
	# the check of every few minutes reads everything, the checks of the connections in between use the last reading
	assert asked == [
		{"volume_max_age": 0.0, "nodes_max_age": 0.0},
		{"volume_max_age": interval, "nodes_max_age": interval},
	]
