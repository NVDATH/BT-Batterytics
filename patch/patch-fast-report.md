# Patch: the report reads the devices faster (list of devices of Windows kept), volumes read by a lighter way

Files to open before applying: bluetooth.py, __init__.py, tests/test_alerts.py

@@@ PATCH 1/6 | addon/globalPlugins/btBatterytics/bluetooth.py | The list of the devices of Windows can be used again; the scan is split in two
@@@ OLD
def collect_bluetooth_battery(volume_max_age: float = 0.0) -> list[BluetoothDevice]:
	"""Collect battery info for all Bluetooth devices.

	Returns a list of BluetoothDevice (display name, battery percent, sort rank, connection type, last used
	time in local time, key) sorted by (sort_rank, name_lower).

	last_used_local is a naive datetime in local time sourced from
	BLUETOOTH_DEVICE_INFO.stLastUsed — a value Windows stores in the Registry
	and keeps across reboots and NVDA restarts. No separate monitoring timer
	is needed; the value is read fresh on every scan.
	"""
	started = time.perf_counter()
	device_info_set = SetupDiGetClassDevsW(None, None, None, DIGCF_PRESENT | DIGCF_ALLCLASSES)
	if not device_info_set or device_info_set == INVALID_HANDLE_VALUE:
		raise OSError(f"SetupDiGetClassDevsW failed: {ctypes.get_last_error()}")

	root_names: dict[str, str] = {}
	root_instance_ids: dict[str, str] = {}
	root_conn_types: dict[str, str] = {}
	battery_candidates: list[tuple[str | None, str, int, str, str]] = []

	try:
		index = 0
		while True:
			devinfo = SP_DEVINFO_DATA()
			devinfo.cbSize = ctypes.sizeof(SP_DEVINFO_DATA)
			if not SetupDiEnumDeviceInfo(device_info_set, index, ctypes.byref(devinfo)):
				if ctypes.get_last_error() == ERROR_NO_MORE_ITEMS:
					break
				raise OSError(f"SetupDiEnumDeviceInfo failed: {ctypes.get_last_error()}")

			index += 1
			instance_id = _get_instance_id(device_info_set, devinfo)
			if not instance_id:
				continue

			upper_id = instance_id.upper()
			if not (
				upper_id.startswith("BTHENUM\\")
				or upper_id.startswith("BTHLE\\")
				or upper_id.startswith("BTHLEDEVICE\\")
			):
				continue

			conn_type = _detect_conn_type(instance_id)
			name = _read_device_name(device_info_set, devinfo) or instance_id
			address = _extract_bt_address(instance_id)
			if (upper_id.startswith("BTHENUM\\DEV_") or upper_id.startswith("BTHLE\\DEV_")) and address:
				root_names[address] = name
				root_instance_ids[address] = instance_id
				root_conn_types[address] = conn_type

			battery = _read_battery_percent(instance_id)
			if battery is not None:
				battery_candidates.append((address, name, battery, instance_id, conn_type))
	finally:
		SetupDiDestroyDeviceInfoList(device_info_set)

	enumerated = time.perf_counter()
	classic_states = _collect_classic_connection_states()
	classic_done = time.perf_counter()
	results: dict[str, BluetoothDevice] = {}
	for address, node_name, battery, instance_id, node_conn_type in battery_candidates:
		display_name = root_names.get(address or "", node_name)
		final_conn_type = root_conn_types.get(address or "", node_conn_type)
		key = address or instance_id
		sort_rank = _connection_sort_rank(
			address,
			instance_id,
			root_instance_ids.get(address or ""),
			classic_states,
		)
		last_used: datetime | None = None
		if address and address in classic_states:
			last_used = classic_states[address][1]
		results[key] = BluetoothDevice(display_name, battery, sort_rank, final_conn_type, last_used, key)

	devices = sorted(results.values(), key=lambda device: (device.sort_rank, device.name.lower()))
	ranked = time.perf_counter()
	devices = _add_volumes(devices, volume_max_age)
	finished = time.perf_counter()
	logHandler.log.info(
		f"BT-Batterytics: scan of {len(devices)} devices: "
		f"windows devices {(enumerated - started) * 1000:.0f} ms, "
		f"Classic states {(classic_done - enumerated) * 1000:.0f} ms, "
		f"status of each device {(ranked - classic_done) * 1000:.0f} ms, "
		f"volumes {(finished - ranked) * 1000:.0f} ms",
	)
	return devices
@@@ NEW
class _BluetoothNodes(NamedTuple):
	"""What the list of the devices of Windows says about the Bluetooth ones.

	It changes only when a device is paired, removed or renamed, so scans can use it again. Making it takes most
	of the time of a scan: Windows lists every device of the computer, not only the Bluetooth ones.
	"""

	# (address, name, instance ID, connection type) of every Bluetooth node
	nodes: list[tuple[str | None, str, str, str]]
	root_names: dict[str, str]
	root_instance_ids: dict[str, str]
	root_conn_types: dict[str, str]
	# The Classic devices that Windows knew when the list was made: another set means a device was paired or removed.
	classic_addresses: frozenset
	made_at: float


# The list made by the last scan that listed the devices of Windows.
_nodes_cache: _BluetoothNodes | None = None


def _enumerate_bluetooth_nodes():
	"""List the devices of Windows and keep the Bluetooth ones: (nodes, root names, root instance IDs, root types)."""
	device_info_set = SetupDiGetClassDevsW(None, None, None, DIGCF_PRESENT | DIGCF_ALLCLASSES)
	if not device_info_set or device_info_set == INVALID_HANDLE_VALUE:
		raise OSError(f"SetupDiGetClassDevsW failed: {ctypes.get_last_error()}")

	root_names: dict[str, str] = {}
	root_instance_ids: dict[str, str] = {}
	root_conn_types: dict[str, str] = {}
	nodes: list[tuple[str | None, str, str, str]] = []

	try:
		index = 0
		while True:
			devinfo = SP_DEVINFO_DATA()
			devinfo.cbSize = ctypes.sizeof(SP_DEVINFO_DATA)
			if not SetupDiEnumDeviceInfo(device_info_set, index, ctypes.byref(devinfo)):
				if ctypes.get_last_error() == ERROR_NO_MORE_ITEMS:
					break
				raise OSError(f"SetupDiEnumDeviceInfo failed: {ctypes.get_last_error()}")

			index += 1
			instance_id = _get_instance_id(device_info_set, devinfo)
			if not instance_id:
				continue

			upper_id = instance_id.upper()
			if not (
				upper_id.startswith("BTHENUM\\")
				or upper_id.startswith("BTHLE\\")
				or upper_id.startswith("BTHLEDEVICE\\")
			):
				continue

			conn_type = _detect_conn_type(instance_id)
			name = _read_device_name(device_info_set, devinfo) or instance_id
			address = _extract_bt_address(instance_id)
			if (upper_id.startswith("BTHENUM\\DEV_") or upper_id.startswith("BTHLE\\DEV_")) and address:
				root_names[address] = name
				root_instance_ids[address] = instance_id
				root_conn_types[address] = conn_type

			nodes.append((address, name, instance_id, conn_type))
	finally:
		SetupDiDestroyDeviceInfoList(device_info_set)

	return nodes, root_names, root_instance_ids, root_conn_types


def collect_bluetooth_battery(volume_max_age: float = 0.0, nodes_max_age: float = 0.0) -> list[BluetoothDevice]:
	"""Collect battery info for all Bluetooth devices.

	Returns a list of BluetoothDevice (display name, battery percent, sort rank, connection type, last used
	time in local time, key) sorted by (sort_rank, name_lower).

	last_used_local is a naive datetime in local time sourced from
	BLUETOOTH_DEVICE_INFO.stLastUsed — a value Windows stores in the Registry
	and keeps across reboots and NVDA restarts. No separate monitoring timer
	is needed; the value is read fresh on every scan.

	The battery level and the connection status are always read again. What takes time is the list of the
	devices of Windows (nodes_max_age, in seconds: a list made less than that long ago is used again, unless the
	Classic devices of Windows are not the same as then) and the volume of the audio outputs (volume_max_age, the
	same for the volumes read last).
	"""
	global _nodes_cache
	started = time.perf_counter()
	cached = _nodes_cache
	classic_states = None
	use_cached = nodes_max_age > 0 and cached is not None and time.monotonic() - cached.made_at <= nodes_max_age
	if use_cached:
		classic_states = _collect_classic_connection_states()
		# A Classic device that was paired or removed since: the list has to be made again.
		use_cached = frozenset(classic_states) == cached.classic_addresses
	if not use_cached:
		nodes, root_names, root_instance_ids, root_conn_types = _enumerate_bluetooth_nodes()
		classic_states = _collect_classic_connection_states()
		_nodes_cache = cached = _BluetoothNodes(
			nodes,
			root_names,
			root_instance_ids,
			root_conn_types,
			frozenset(classic_states),
			time.monotonic(),
		)
	listed = time.perf_counter()
	results: dict[str, BluetoothDevice] = {}
	for address, node_name, instance_id, node_conn_type in cached.nodes:
		battery = _read_battery_percent(instance_id)
		if battery is None:
			continue
		display_name = cached.root_names.get(address or "", node_name)
		final_conn_type = cached.root_conn_types.get(address or "", node_conn_type)
		key = address or instance_id
		sort_rank = _connection_sort_rank(
			address,
			instance_id,
			cached.root_instance_ids.get(address or ""),
			classic_states,
		)
		last_used: datetime | None = None
		if address and address in classic_states:
			last_used = classic_states[address][1]
		results[key] = BluetoothDevice(display_name, battery, sort_rank, final_conn_type, last_used, key)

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
@@@ END

@@@ PATCH 2/6 | addon/globalPlugins/btBatterytics/__init__.py | The checks every few seconds use the volumes and the list of devices made last
@@@ OLD
	def _monitor_scan(self):
		try:
			results = collect_bluetooth_battery()
		except Exception:
			log.exception("BT-Batterytics: background monitor scan failed")
			return
@@@ NEW
	def _monitor_scan(self):
		interval = _monitor_interval_ms() / 1000
		# The checks of the connections (every few seconds) need neither the volume nor a new list of the devices of
		# Windows: only the check that is done every few minutes does. The others use what was read last.
		slow_due = time.monotonic() - self._last_slow_check >= interval - 1
		age = 0.0 if slow_due else interval
		try:
			results = collect_bluetooth_battery(volume_max_age=age, nodes_max_age=age)
		except Exception:
			log.exception("BT-Batterytics: background monitor scan failed")
			return
@@@ END

@@@ PATCH 3/6 | addon/globalPlugins/btBatterytics/__init__.py | The check every few minutes is the one that was decided before the scan
@@@ OLD
		if time.monotonic() - self._last_slow_check >= _monitor_interval_ms() / 1000 - 1:
			self._last_slow_check = time.monotonic()
@@@ NEW
		if slow_due:
			self._last_slow_check = time.monotonic()
@@@ END

@@@ PATCH 4/6 | addon/globalPlugins/btBatterytics/__init__.py | The report uses the list of the devices of Windows that the checks made
@@@ OLD
		volume_age = 0.0 if conf["reportVolume"] else _monitor_interval_ms() / 1000
		try:
			results = collect_bluetooth_battery(volume_max_age=volume_age)
@@@ NEW
		volume_age = 0.0 if conf["reportVolume"] else _monitor_interval_ms() / 1000
		try:
			# The list of the devices of Windows is made again every few minutes by the checks: the report only
			# reads the battery levels and the connection status again, which is quick.
			results = collect_bluetooth_battery(volume_max_age=volume_age, nodes_max_age=_monitor_interval_ms() / 1000)
@@@ END

@@@ PATCH 5/6 | tests/test_alerts.py | The fake scan takes the ages of the volumes and of the list
@@@ OLD
	bt.package.collect_bluetooth_battery = lambda: results
@@@ NEW
	bt.package.collect_bluetooth_battery = lambda **kwargs: results
@@@ END

@@@ PATCH 6/6 | tests/test_alerts.py | The fake scan takes the ages (interval test)
@@@ OLD
	monkeypatch.setattr(bt.package, "collect_bluetooth_battery", lambda: [])
@@@ NEW
	monkeypatch.setattr(bt.package, "collect_bluetooth_battery", lambda **kwargs: [])
@@@ END
