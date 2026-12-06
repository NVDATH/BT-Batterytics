# Patch: readings files named after the devices

Files to open before applying: usage.py

@@@ PATCH 1/3 | addon/globalPlugins/btBatterytics/usage.py | Keep the readings file name of each device in the records
@@@ OLD
							"note": str(entry.get("note") or ""),

@@@ NEW
							"note": str(entry.get("note") or ""),
							"readings_file": str(entry.get("readings_file") or "") or None,

@@@ END

@@@ PATCH 2/3 | addon/globalPlugins/btBatterytics/usage.py | Tell the readings log which file belongs to which device
@@@ OLD
		self._data: dict[str, dict] = self._load()

@@@ NEW
		self._data: dict[str, dict] = self._load()
		self.readings.set_files(
			{key: entry["readings_file"] for key, entry in self._data.items() if entry.get("readings_file")},
		)

@@@ END

@@@ PATCH 3/3 | addon/globalPlugins/btBatterytics/usage.py | Name the readings files after the devices
@@@ OLD
			ignored = {key for key, entry in self._data.items() if entry["ignored"]}
		# The detailed readings of the devices that are measured, when the setting is on (outside the lock).
		self.readings.record(results, now, events, ignored)

@@@ NEW
			# Devices that are not measured, or that have no record yet (a disconnected device never seen before),
			# have no detailed readings.
			skipped = {key for key, entry in self._data.items() if entry["ignored"]}
			skipped |= {device.key for device in results if device.key not in self._data}
			names = {device.key: self._data[device.key]["alias"] or device.name for device in results if device.key in self._data}
		# The detailed readings, when the setting is on (outside the lock). The files are named after the devices.
		files = self.readings.record(results, now, events, skipped, names)
		if files:
			self._remember_readings_files(files)

	def _remember_readings_files(self, files: dict[str, str]) -> None:
		"""Save which readings file belongs to which device, so that the file is found again after a restart."""
		with self._lock:
			changed = False
			for key, filename in files.items():
				entry = self._data.get(key)
				if entry is not None and entry.get("readings_file") != filename:
					entry["readings_file"] = filename
					changed = True
			if changed:
				self._save()

@@@ END
