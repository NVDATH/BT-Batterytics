# Patch: remove the temporary timing lines

Files to open before applying: bluetooth.py, __init__.py

@@@ PATCH 1/7 | addon/globalPlugins/btBatterytics/bluetooth.py | Remove the temporary timing: import
@@@ OLD
from typing import NamedTuple
import addonHandler
import logHandler
@@@ NEW
from typing import NamedTuple
import addonHandler
@@@ END

@@@ PATCH 2/7 | addon/globalPlugins/btBatterytics/bluetooth.py | Remove the temporary timing: start
@@@ OLD
	global _nodes_cache
	started = time.perf_counter()
	cached = _nodes_cache
@@@ NEW
	global _nodes_cache
	cached = _nodes_cache
@@@ END

@@@ PATCH 3/7 | addon/globalPlugins/btBatterytics/bluetooth.py | Remove the temporary timing: list
@@@ OLD
	listed = time.perf_counter()
	results: dict[str, BluetoothDevice] = {}
@@@ NEW
	results: dict[str, BluetoothDevice] = {}
@@@ END

@@@ PATCH 4/7 | addon/globalPlugins/btBatterytics/bluetooth.py | Remove the temporary timing: end
@@@ OLD
	devices = sorted(results.values(), key=lambda device: (device.sort_rank, device.name.lower()))
	ranked = time.perf_counter()
	devices = _add_volumes(devices, volume_max_age)
	finished = time.perf_counter()
	logHandler.log.info(
		f"BT-Batterytics: scan of {len(devices)} devices: "
		f"list of devices {(listed - started) * 1000:.0f} ms ({'used again' if use_cached else 'made'}), "
		f"battery and status of each device {(ranked - listed) * 1000:.0f} ms, "
		f"volumes {(finished - ranked) * 1000:.0f} ms",
	)
	return devices
@@@ NEW
	devices = sorted(results.values(), key=lambda device: (device.sort_rank, device.name.lower()))
	return _add_volumes(devices, volume_max_age)
@@@ END

@@@ PATCH 5/7 | addon/globalPlugins/btBatterytics/__init__.py | Remove the temporary timing of the report
@@@ OLD
		started = time.perf_counter()
		conf = config.conf["btBatterytics"]
@@@ NEW
		conf = config.conf["btBatterytics"]
@@@ END

@@@ PATCH 6/7 | addon/globalPlugins/btBatterytics/__init__.py | Remove the temporary timing of the report: scan
@@@ OLD
			wx.CallAfter(ui.message, _("Bluetooth battery detection failed."))
			return
		scanned = time.perf_counter()
@@@ NEW
			wx.CallAfter(ui.message, _("Bluetooth battery detection failed."))
			return
@@@ END

@@@ PATCH 7/7 | addon/globalPlugins/btBatterytics/__init__.py | Remove the temporary timing of the report: line
@@@ OLD
			self._queue_case_questions()
		log.info(
			f"BT-Batterytics: report: {(scanned - started) * 1000:.0f} ms to scan, "
			f"{(time.perf_counter() - scanned) * 1000:.0f} ms to update the records",
		)
@@@ NEW
			self._queue_case_questions()
@@@ END
