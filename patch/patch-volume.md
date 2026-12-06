# Patch: volume of the audio output of the devices

Files to open before applying: bluetooth.py, usage.py, stats.py, settings.py, __init__.py

@@@ PATCH 1/23 | addon/globalPlugins/btBatterytics/bluetooth.py | Import the reading of the volumes
@@@ OLD
from typing import NamedTuple
import addonHandler

@@@ NEW
from typing import NamedTuple
import addonHandler

from .audio import read_device_volumes

@@@ END

@@@ PATCH 2/23 | addon/globalPlugins/btBatterytics/bluetooth.py | A device has the volume of its audio output
@@@ OLD
	# Stable identity of the device: its Bluetooth address (or its instance ID). The name can change.
	key: str

@@@ NEW
	# Stable identity of the device: its Bluetooth address (or its instance ID). The name can change.
	key: str
	# The volume (percent) of the audio output of the device and whether it is muted. None if the device has no
	# audio output that Windows shows as active (a keyboard, a mouse, headphones that are not connected).
	volume: int | None = None
	muted: bool = False


def _add_volumes(devices: list[BluetoothDevice]) -> list[BluetoothDevice]:
	"""The devices, with the volume of their audio output when they have one."""
	volumes = read_device_volumes([(d.key, d.name) for d in devices if d.sort_rank != CONNECTION_DISCONNECTED])
	return [
		device._replace(volume=volumes[device.key][0], muted=volumes[device.key][1])
		if device.key in volumes
		else device
		for device in devices
	]

@@@ END

@@@ PATCH 3/23 | addon/globalPlugins/btBatterytics/bluetooth.py | Add the volumes to the scan
@@@ OLD
	return sorted(results.values(), key=lambda device: (device.sort_rank, device.name.lower()))

@@@ NEW
	return _add_volumes(sorted(results.values(), key=lambda device: (device.sort_rank, device.name.lower())))

@@@ END

@@@ PATCH 4/23 | addon/globalPlugins/btBatterytics/usage.py | Load the average volume of the finished cycles
@@@ OLD
										"note": str(record.get("note") or ""),
									},

@@@ NEW
										"note": str(record.get("note") or ""),
										"vol": self._optional_number(record.get("vol"), int),
									},

@@@ END

@@@ PATCH 5/23 | addon/globalPlugins/btBatterytics/usage.py | Load the volume counted in the cycle in progress
@@@ OLD
							"active": float(entry.get("active") or 0.0),

@@@ NEW
							"active": float(entry.get("active") or 0.0),
							"vol_sum": float(entry.get("vol_sum") or 0.0),
							"vol_secs": float(entry.get("vol_secs") or 0.0),

@@@ END

@@@ PATCH 6/23 | addon/globalPlugins/btBatterytics/usage.py | Count the volume of the time that is counted
@@@ OLD
					if not entry["elapsed"] and battery <= entry["level"]:
						entry["active"] += delta

@@@ NEW
					if not entry["elapsed"] and battery <= entry["level"]:
						entry["active"] += delta
						if device.volume is not None:
							# The loudness of the time that is counted, for the average volume of the cycle.
							# A muted device counts as 0.
							entry["vol_sum"] = entry.get("vol_sum", 0.0) + (0 if device.muted else device.volume) * delta
							entry["vol_secs"] = entry.get("vol_secs", 0.0) + delta

@@@ END

@@@ PATCH 7/23 | addon/globalPlugins/btBatterytics/usage.py | The average volume goes into the finished cycle
@@@ OLD
								"from": entry["start_level"],
								"to": entry["min_level"],
							},

@@@ NEW
								"from": entry["start_level"],
								"to": entry["min_level"],
								"vol": self._average_volume(entry),
							},

@@@ END

@@@ PATCH 8/23 | addon/globalPlugins/btBatterytics/usage.py | A new cycle starts without volume
@@@ OLD
					entry["active"] = 0.0
					entry["cycle_start"] = recharged_at

@@@ NEW
					entry["active"] = 0.0
					entry["vol_sum"] = entry["vol_secs"] = 0.0
					entry["cycle_start"] = recharged_at

@@@ END

@@@ PATCH 9/23 | addon/globalPlugins/btBatterytics/usage.py | The average volume of a cycle
@@@ OLD
	def _entry_for(self, device):
@@@ NEW
	@staticmethod
	def _average_volume(entry: dict) -> int | None:
		"""The average volume (percent) of the cycle in progress, over the time that is counted.

		None if the volume is known for less than half of that time (for example the cycle began before the
		volume was recorded, or the device has no audio output): a figure from a short part is misleading.
		"""
		seconds = entry.get("vol_secs", 0.0)
		if seconds <= 0 or seconds < entry["active"] / 2:
			return None
		return round(entry.get("vol_sum", 0.0) / seconds)

	def _entry_for(self, device):
@@@ END

@@@ PATCH 10/23 | addon/globalPlugins/btBatterytics/usage.py | The statistics get the average volume of the cycle in progress
@@@ OLD
						"charge_at": entry["charge_at"],
						"note": entry["note"],

@@@ NEW
						"charge_at": entry["charge_at"],
						"note": entry["note"],
						"vol": self._average_volume(entry),

@@@ END

@@@ PATCH 11/23 | addon/globalPlugins/btBatterytics/usage.py | Restarting the cycle restarts its volume
@@@ OLD
			entry["active"] = 0.0
			entry["cycle_start"] = time.time()
			if entry["level"] is not None:

@@@ NEW
			entry["active"] = 0.0
			entry["vol_sum"] = entry["vol_secs"] = 0.0
			entry["cycle_start"] = time.time()
			if entry["level"] is not None:

@@@ END

@@@ PATCH 12/23 | addon/globalPlugins/btBatterytics/usage.py | Changing the way the time is counted restarts the volume
@@@ OLD
			entry["last_seen"] = None
			entry["last_obs"] = None
			if entry["level"] is not None:

@@@ NEW
			entry["last_seen"] = None
			entry["last_obs"] = None
			entry["vol_sum"] = entry["vol_secs"] = 0.0
			if entry["level"] is not None:

@@@ END

@@@ PATCH 13/23 | addon/globalPlugins/btBatterytics/stats.py | Format a volume
@@@ OLD
def _format_battery_range(start: int | None, end: int | None) -> str:
@@@ NEW
def _format_volume(volume: int | None) -> str:
	if volume is None:
		return ""
	# Translators: an audio volume in percent, for example '45%'
	return _("{volume}%").format(volume=volume)


def _format_battery_range(start: int | None, end: int | None) -> str:
@@@ END

@@@ PATCH 14/23 | addon/globalPlugins/btBatterytics/stats.py | Volume column of the cycle list
@@@ OLD
		("full_charge", _("Full charge (est.)"), 130),
		("ended", _("Ended"), 150),

@@@ NEW
		("full_charge", _("Full charge (est.)"), 130),
		# Translators: column header of the cycle list: the average volume of the audio output of the device
		("volume", _("Volume (avg)"), 100),
		("ended", _("Ended"), 150),

@@@ END

@@@ PATCH 15/23 | addon/globalPlugins/btBatterytics/stats.py | Detail header for the average volume
@@@ OLD
		_("Ended (ISO 8601)"),
		_("Drain rate (points/hour)"),
	)

@@@ NEW
		_("Ended (ISO 8601)"),
		_("Drain rate (points/hour)"),
		# Translators: extra column header of the exports with detailed values
		_("Average volume (%)"),
	)

@@@ END

@@@ PATCH 16/23 | addon/globalPlugins/btBatterytics/stats.py | Volume of the cycle in progress
@@@ OLD
					_STATS_MIN_DROP_NOW,
				),
				"",
				_describe_basis(current["elapsed"]),

@@@ NEW
					_STATS_MIN_DROP_NOW,
				),
				_format_volume(current["vol"]),
				"",
				_describe_basis(current["elapsed"]),

@@@ END

@@@ PATCH 17/23 | addon/globalPlugins/btBatterytics/stats.py | Detailed volume of the cycle in progress
@@@ OLD
				_rounded(
					_cycle_drain_rate(current["secs"], current["from"], current["to"], _STATS_MIN_DROP_NOW),
				),
			),
		)
		finished_rows = []

@@@ NEW
				_rounded(
					_cycle_drain_rate(current["secs"], current["from"], current["to"], _STATS_MIN_DROP_NOW),
				),
				current["vol"],
			),
		)
		finished_rows = []

@@@ END

@@@ PATCH 18/23 | addon/globalPlugins/btBatterytics/stats.py | Volume of a finished cycle
@@@ OLD
						_format_full_charge(record["secs"], record["from"], record["to"], span),
						_format_timestamp(record["end"]),

@@@ NEW
						_format_full_charge(record["secs"], record["from"], record["to"], span),
						_format_volume(record.get("vol")),
						_format_timestamp(record["end"]),

@@@ END

@@@ PATCH 19/23 | addon/globalPlugins/btBatterytics/stats.py | Detailed volume of a finished cycle
@@@ OLD
						_rounded(_cycle_drain_rate(record["secs"], record["from"], record["to"])),
					),
				),
			)
		blocks.append(
@@@ NEW
						_rounded(_cycle_drain_rate(record["secs"], record["from"], record["to"])),
						record.get("vol"),
					),
				),
			)
		blocks.append(
@@@ END

@@@ PATCH 20/23 | addon/globalPlugins/btBatterytics/__init__.py | Say the volume in the report
@@@ OLD
				base = _("{name} battery {battery}%").format(name=name, battery=device.battery)

			# Append duration for connected devices when requested.

@@@ NEW
				base = _("{name} battery {battery}%").format(name=name, battery=device.battery)

			if conf["reportVolume"] and device.volume is not None:
				if device.muted:
					# Translators: appended to a device line when its audio output is muted, e.g. 'Rose battery 85%, volume muted'
					base = _("{device_info}, volume muted").format(device_info=base)
				else:
					# Translators: appended to a device line, e.g. 'Rose battery 85%, volume 40%'
					base = _("{device_info}, volume {volume}%").format(device_info=base, volume=device.volume)

			# Append duration for connected devices when requested.

@@@ END

@@@ PATCH 21/23 | addon/globalPlugins/btBatterytics/settings.py | Configuration: volume in the report
@@@ OLD
	"readingsMaxDays": "integer(default=90, min=0, max=3650)",

@@@ NEW
	"readingsMaxDays": "integer(default=90, min=0, max=3650)",
	"reportVolume": "boolean(default=False)",

@@@ END

@@@ PATCH 22/23 | addon/globalPlugins/btBatterytics/settings.py | Settings: check box for the volume
@@@ OLD
		# --- Display group ---

@@@ NEW
		# Translators: label of a check box in the settings: says the volume of the audio output of each device
		self.reportVolumeCheckbox = sHelper.addItem(
			wx.CheckBox(self, label=_("Show the &audio volume of devices")),
		)
		self.reportVolumeCheckbox.SetValue(config.conf["btBatterytics"]["reportVolume"])

		# --- Display group ---

@@@ END

@@@ PATCH 23/23 | addon/globalPlugins/btBatterytics/settings.py | Settings: save the volume option
@@@ OLD
		config.conf["btBatterytics"]["reportUnknown"] = self.reportUnknownCheckbox.GetValue()

@@@ NEW
		config.conf["btBatterytics"]["reportUnknown"] = self.reportUnknownCheckbox.GetValue()
		config.conf["btBatterytics"]["reportVolume"] = self.reportVolumeCheckbox.GetValue()

@@@ END
