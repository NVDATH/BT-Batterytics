"""The data folder of the add-on, and the detailed battery readings (one JSON Lines file for each device)."""

from __future__ import annotations

import hashlib
import json
import os
import re
import threading

import config
import globalVars
import logHandler

log = logHandler.log

# The data folder, in the NVDA configuration folder: it holds the main records file and the readings folder.
DATA_FOLDER_NAME = "btBatterytics"
USAGE_FILE_NAME = "usage.json"
READINGS_FOLDER_NAME = "readings"
# A reading is also written when nothing changed for this long, so that a quiet period shows in the file.
_HEARTBEAT_SECONDS = 30 * 60
# How often the readings older than the limit of the settings are deleted.
_PRUNE_EVERY_SECONDS = 24 * 3600
# Characters that a file name cannot have on Windows, and the names that Windows keeps for itself.
_INVALID_CHARACTERS = re.compile(r'[\\/:*?"<>|\x00-\x1f]')
_RESERVED_NAMES = {
	"CON",
	"PRN",
	"AUX",
	"NUL",
	*(f"COM{i}" for i in range(1, 10)),
	*(f"LPT{i}" for i in range(1, 10)),
}


def data_dir() -> str:
	"""The data folder of the add-on."""
	return os.path.join(globalVars.appArgs.configPath, DATA_FOLDER_NAME)


def _safe_stem(name: str | None) -> str:
	"""A file name (without its extension) made from the name of a device, as the user sees it."""
	stem = _INVALID_CHARACTERS.sub("", name or "")
	stem = re.sub(r"\s+", " ", stem).strip(" .")[:80].strip(" .")
	if not stem:
		return "device"
	if stem.split(".")[0].upper() in _RESERVED_NAMES:
		stem += "_"
	return stem


def _old_file_name(key: str) -> str:
	"""The name of the readings file of a device in the first version of the readings: made from its key.

	Such a file is found and renamed to the name of the device the first time the device is recorded.
	"""
	if re.fullmatch(r"[0-9A-Fa-f]{12}", key):
		return key.upper() + ".jsonl"
	safe = re.sub(r"[^0-9A-Za-z_.-]", "_", key)[:60]
	return f"{safe}-{hashlib.sha1(key.encode('utf-8')).hexdigest()[:8]}.jsonl"


def _lacks_final_newline(path: str) -> bool:
	"""Whether a file ends in the middle of a line (for example after a crash)."""
	try:
		with open(path, "rb") as f:
			f.seek(0, os.SEEK_END)
			if f.tell() == 0:
				return False
			f.seek(-1, os.SEEK_END)
			return f.read(1) != b"\n"
	except OSError:
		return False


class ReadingsLog:
	"""Writes the raw battery level of each device, when it is new information.

	One line of JSON is added to the file of the device (readings folder of the data folder) when the level or
	the connection status changed since the previous line, when the device is recharged, or when nothing was
	written for half an hour. A line is {"t": epoch seconds, "l": battery level, "s": status, "e": event,
	"v": volume, "m": 1}. The status is 0 connected, 1 unknown, 2 disconnected. The event is only there for
	"recharge", the scan in which a recharge was detected. The level is the one Windows reports, before any
	filtering. The volume (percent) of the audio output of the device is only there if the device has one that
	is active, and "m" is only there when that output is muted. A change of the volume or of the mute also
	gives a line.

	The file is named after the device, as the user sees it (the name of its own if it has one, else the name
	Windows gave), for example "Rose.jsonl". Two devices with the same name get "Rose (2).jsonl". The file
	follows the device when it is renamed. Which file belongs to which device is kept in the records file
	(see UsageTracker), the name is only a label.

	Only a line is added each time, so writing does not slow down as the files grow. It is called from the
	background threads that scan the devices.
	"""

	def __init__(self):
		self._lock = threading.Lock()
		# The file name of each device, from the records file.
		self._files: dict[str, str] = {}
		# Level, status and time of the line written last, for each device (this session only).
		self._last: dict[str, tuple[int, int, float, int | None, bool]] = {}
		# The devices whose file was checked for an unfinished last line.
		self._started: set[str] = set()
		# The devices whose file could not be renamed (for example it is open in another program): not tried again
		# for the same name.
		self._rename_failed: dict[str, str] = {}
		self._last_prune: float | None = None

	@staticmethod
	def folder() -> str:
		return os.path.join(data_dir(), READINGS_FOLDER_NAME)

	def set_files(self, files: dict[str, str]) -> None:
		"""The file name of each device, as saved in the records file."""
		with self._lock:
			self._files = dict(files)

	def path_for(self, key: str) -> str:
		return os.path.join(self.folder(), self._files.get(key) or _old_file_name(key))

	@classmethod
	def total_size(cls) -> int:
		"""The size in bytes of all the readings files."""
		total = 0
		try:
			for name in os.listdir(cls.folder()):
				if name.endswith(".jsonl"):
					total += os.path.getsize(os.path.join(cls.folder(), name))
		except OSError:
			pass
		return total

	def record(
		self,
		results,
		now: float,
		events: dict | None = None,
		skip=(),
		names: dict | None = None,
	) -> dict:
		"""Write the readings of one scan that are new information. Nothing is written if the setting is off.

		events: {device key: event name}. skip: the keys of devices that are not recorded. names: {device key:
		name to show}, which gives the name of the file. Returns the file names that are new or changed
		({device key: file name}), to be saved in the records file.
		"""
		if not config.conf["btBatterytics"]["recordReadings"]:
			return {}
		events = events or {}
		names = names or {}
		changes: dict[str, str] = {}
		with self._lock:
			for device in results:
				key = device.key
				if key in skip:
					continue
				filename = self._resolve(key, names.get(key) or device.name)
				if self._files.get(key) != filename:
					self._files[key] = filename
					changes[key] = filename
				event = events.get(key)
				last = self._last.get(key)
				if not (
					event
					or last is None
					or last[0] != device.battery
					or last[1] != device.sort_rank
					or last[3] != device.volume
					or last[4] != device.muted
					or now - last[2] >= _HEARTBEAT_SECONDS
				):
					continue
				data = {"t": int(now), "l": device.battery, "s": device.sort_rank}
				if event:
					data["e"] = event
				if device.volume is not None:
					data["v"] = device.volume
					if device.muted:
						data["m"] = 1
				if self._append(key, json.dumps(data, separators=(",", ":"))):
					self._last[key] = (device.battery, device.sort_rank, now, device.volume, device.muted)
			self._prune_if_due(now)
		return changes

	def _resolve(self, key: str, name: str) -> str:
		"""The file name for a device: the one it has if it still fits its name, else a new one (renaming the file)."""
		stem = _safe_stem(name)
		folder = self.folder()
		current = self._files.get(key)
		if current is None and os.path.exists(os.path.join(folder, _old_file_name(key))):
			current = _old_file_name(key)
		if current is not None:
			if re.fullmatch(re.escape(stem) + r"( \(\d+\))?\.jsonl", current, re.IGNORECASE):
				return current
			if self._rename_failed.get(key) == stem:
				return current
		taken = {other.lower() for other_key, other in self._files.items() if other_key != key}
		candidate = stem + ".jsonl"
		number = 2
		while True:
			ours = current is not None and candidate.lower() == current.lower()
			if candidate.lower() not in taken and (
				ours or not os.path.exists(os.path.join(folder, candidate))
			):
				break
			candidate = f"{stem} ({number}).jsonl"
			number += 1
		if current is not None and current != candidate and os.path.exists(os.path.join(folder, current)):
			try:
				os.replace(os.path.join(folder, current), os.path.join(folder, candidate))
			except OSError:
				log.exception("BT-Batterytics: could not rename the file of the detailed readings")
				self._rename_failed[key] = stem
				return current
			self._started.discard(key)
		return candidate

	def _append(self, key: str, line: str) -> bool:
		try:
			os.makedirs(self.folder(), exist_ok=True)
			path = self.path_for(key)
			prefix = ""
			if key not in self._started:
				self._started.add(key)
				if _lacks_final_newline(path):
					prefix = "\n"
			with open(path, "a", encoding="utf-8", newline="\n") as f:
				f.write(prefix + line + "\n")
			return True
		except OSError:
			log.exception("BT-Batterytics: could not write a detailed reading")
			return False

	def _prune_if_due(self, now: float) -> None:
		if self._last_prune is not None and now - self._last_prune < _PRUNE_EVERY_SECONDS:
			return
		self._last_prune = now
		self._prune_files(now)

	def prune(self, now: float) -> None:
		"""Delete the readings older than the limit of the settings, now."""
		with self._lock:
			self._last_prune = now
			self._prune_files(now)

	def _prune_files(self, now: float) -> None:
		days = config.conf["btBatterytics"]["readingsMaxDays"]
		if not days:
			return
		cutoff = now - days * 86400
		try:
			names = [name for name in os.listdir(self.folder()) if name.endswith(".jsonl")]
		except OSError:
			return
		for name in names:
			path = os.path.join(self.folder(), name)
			try:
				with open(path, "r", encoding="utf-8", errors="replace") as f:
					lines = f.read().splitlines()
				kept = []
				for line in lines:
					try:
						if json.loads(line)["t"] >= cutoff:
							kept.append(line)
					except (ValueError, KeyError, TypeError):
						# A damaged line is dropped.
						continue
				if len(kept) == len(lines):
					continue
				if not kept:
					os.remove(path)
					continue
				tmp_path = path + ".tmp"
				with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
					f.write("\n".join(kept) + "\n")
				os.replace(tmp_path, path)
			except OSError:
				log.exception("BT-Batterytics: could not delete old detailed readings")

	def delete(self, key: str) -> None:
		"""Delete the readings file of a device."""
		with self._lock:
			name = self._files.pop(key, None)
			self._last.pop(key, None)
			self._started.discard(key)
			self._rename_failed.pop(key, None)
			for filename in {name, _old_file_name(key)} - {None}:
				try:
					os.remove(os.path.join(self.folder(), filename))
				except FileNotFoundError:
					pass
				except OSError:
					log.exception("BT-Batterytics: could not delete the detailed readings of a device")
