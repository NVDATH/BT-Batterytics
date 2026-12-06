# Patch: temporary timing lines at the info level (remove after the measurement)

Files to open before applying: bluetooth.py, __init__.py

@@@ PATCH 1/2 | addon/globalPlugins/btBatterytics/bluetooth.py | TEMPORARY: scan timing line at the info level
@@@ OLD
	logHandler.log.debug(
		f"BT-Batterytics: scan of {len(devices)} devices: "

@@@ NEW
	logHandler.log.info(
		f"BT-Batterytics: scan of {len(devices)} devices: "

@@@ END

@@@ PATCH 2/2 | addon/globalPlugins/btBatterytics/__init__.py | TEMPORARY: report timing line at the info level
@@@ OLD
		log.debug(
			f"BT-Batterytics: report: {(scanned - started) * 1000:.0f} ms to scan, "

@@@ NEW
		log.info(
			f"BT-Batterytics: report: {(scanned - started) * 1000:.0f} ms to scan, "

@@@ END
