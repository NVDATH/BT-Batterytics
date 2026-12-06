# Patch: faster report (volume read only when needed) and timing lines in the log

Files to open before applying: bluetooth.py, __init__.py

@@@ PATCH 1/7 | addon/globalPlugins/btBatterytics/bluetooth.py | Imports for the timing lines
@@@ OLD
from typing import NamedTuple
import addonHandler

@@@ NEW
import time
from typing import NamedTuple
import addonHandler
import logHandler

@@@ END

@@@ PATCH 2/7 | addon/globalPlugins/btBatterytics/bluetooth.py | The volumes can come from the last reading
@@@ OLD
def _add_volumes(devices: list[BluetoothDevice]) -> list[BluetoothDevice]:
	"""The devices, with the volume of their audio output when they have one."""
	volumes = read_device_volumes([(d.key, d.name) for d in devices if d.sort_rank != CONNECTION_DISCONNECTED])

@@@ NEW
def _add_volumes(devices: list[BluetoothDevice], max_age: float = 0.0) -> list[BluetoothDevice]:
	"""The devices, with the volume of their audio output when they have one.

	With max_age (seconds) above 0, volumes read less than that long ago are used instead of reading them again.
	"""
	volumes = read_device_volumes(
		[(d.key, d.name) for d in devices if d.sort_rank != CONNECTION_DISCONNECTED],
		max_age,
	)

@@@ END

@@@ PATCH 3/7 | addon/globalPlugins/btBatterytics/bluetooth.py | The scan can use the last volumes
@@@ OLD
def collect_bluetooth_battery() -> list[BluetoothDevice]:

@@@ NEW
def collect_bluetooth_battery(volume_max_age: float = 0.0) -> list[BluetoothDevice]:

@@@ END

@@@ PATCH 4/7 | addon/globalPlugins/btBatterytics/bluetooth.py | Time the scan: start
@@@ OLD
	device_info_set = SetupDiGetClassDevsW(None, None, None, DIGCF_PRESENT | DIGCF_ALLCLASSES)

@@@ NEW
	started = time.perf_counter()
	device_info_set = SetupDiGetClassDevsW(None, None, None, DIGCF_PRESENT | DIGCF_ALLCLASSES)

@@@ END

@@@ PATCH 5/7 | addon/globalPlugins/btBatterytics/bluetooth.py | Time the scan: the devices of Windows and the Classic states
@@@ OLD
	classic_states = _collect_classic_connection_states()
	results: dict[str, BluetoothDevice] = {}

@@@ NEW
	enumerated = time.perf_counter()
	classic_states = _collect_classic_connection_states()
	classic_done = time.perf_counter()
	results: dict[str, BluetoothDevice] = {}

@@@ END

@@@ PATCH 6/7 | addon/globalPlugins/btBatterytics/bluetooth.py | Time the scan: end, and the volumes
@@@ OLD
	return _add_volumes(sorted(results.values(), key=lambda device: (device.sort_rank, device.name.lower())))

@@@ NEW
	devices = sorted(results.values(), key=lambda device: (device.sort_rank, device.name.lower()))
	ranked = time.perf_counter()
	devices = _add_volumes(devices, volume_max_age)
	finished = time.perf_counter()
	logHandler.log.debug(
		f"BT-Batterytics: scan of {len(devices)} devices: "
		f"windows devices {(enumerated - started) * 1000:.0f} ms, "
		f"Classic states {(classic_done - enumerated) * 1000:.0f} ms, "
		f"status of each device {(ranked - classic_done) * 1000:.0f} ms, "
		f"volumes {(finished - ranked) * 1000:.0f} ms",
	)
	return devices

@@@ END

@@@ PATCH 7/7 | addon/globalPlugins/btBatterytics/__init__.py | The report reads the volumes again only when it says them, and is timed
@@@ OLD
		try:
			results = collect_bluetooth_battery()
		except Exception:
			log.exception("BT-Batterytics: battery detection failed")
			wx.CallAfter(ui.message, _("Bluetooth battery detection failed."))
			return

		self._usage_tracker.note_status(results)
		if results:
			self._usage_tracker.update(results, count=config.conf["btBatterytics"]["enableUsageTracking"])
			self._queue_case_questions()

@@@ NEW
		started = time.perf_counter()
		conf = config.conf["btBatterytics"]
		# The volume is read again only if the report says it: else the volume that the last check read is good enough.
		volume_age = 0.0 if conf["reportVolume"] else _monitor_interval_ms() / 1000
		try:
			results = collect_bluetooth_battery(volume_max_age=volume_age)
		except Exception:
			log.exception("BT-Batterytics: battery detection failed")
			wx.CallAfter(ui.message, _("Bluetooth battery detection failed."))
			return
		scanned = time.perf_counter()

		self._usage_tracker.note_status(results)
		if results:
			self._usage_tracker.update(results, count=conf["enableUsageTracking"])
			self._queue_case_questions()
		log.debug(
			f"BT-Batterytics: report: {(scanned - started) * 1000:.0f} ms to scan, "
			f"{(time.perf_counter() - scanned) * 1000:.0f} ms to update the records",
		)

@@@ END
