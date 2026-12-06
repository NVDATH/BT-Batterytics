# Patch: detailed readings per device, and the data folder

Files to open before applying: usage.py, settings.py, __init__.py

@@@ PATCH 1/16 | addon/globalPlugins/btBatterytics/usage.py | Import the data folder and the readings log
@@@ OLD
from .bluetooth import CONNECTION_CONNECTED, CONNECTION_DISCONNECTED

@@@ NEW
from .bluetooth import CONNECTION_CONNECTED, CONNECTION_DISCONNECTED
from .readings import USAGE_FILE_NAME, ReadingsLog, data_dir

@@@ END

@@@ PATCH 2/16 | addon/globalPlugins/btBatterytics/usage.py | The records file moves to the data folder: names
@@@ OLD
# Usage tracking (connected time between two recharges)
_USAGE_FILE_NAME = "btBatterytics_usage.json"

@@@ NEW
# Usage tracking (connected time between two recharges). The records are in the data folder of the add-on.
# Before the data folder existed, the file was in the NVDA configuration folder under this name: it is moved.
_OLD_USAGE_FILE_NAME = "btBatterytics_usage.json"

@@@ END

@@@ PATCH 3/16 | addon/globalPlugins/btBatterytics/usage.py | Open the readings log and the file in the data folder
@@@ OLD
		self._path = os.path.join(globalVars.appArgs.configPath, _USAGE_FILE_NAME)

@@@ NEW
		self._path = os.path.join(data_dir(), USAGE_FILE_NAME)
		self.readings = ReadingsLog()

@@@ END

@@@ PATCH 4/16 | addon/globalPlugins/btBatterytics/usage.py | Move the records file to the data folder
@@@ OLD
	def _take_over_legacy_file(self) -> None:
		"""Copy, once, the data saved under the former name of the add-on. The old file is left as it is."""
		legacy_path = os.path.join(os.path.dirname(self._path), _LEGACY_USAGE_FILE_NAME)
		if not os.path.exists(self._path) and os.path.exists(legacy_path):
			try:
				shutil.copy2(legacy_path, self._path)
			except OSError:
				log.exception("BT-Batterytics: could not take over the data saved under the former name")

@@@ NEW
	def _take_over_legacy_file(self) -> None:
		"""Bring the records to the data folder, once, when the file is not there yet.

		The file of the versions before the data folder is moved. The file saved under the former name of the
		add-on is copied, and the old file is left as it is.
		"""
		if os.path.exists(self._path):
			return
		config_folder = globalVars.appArgs.configPath
		old_path = os.path.join(config_folder, _OLD_USAGE_FILE_NAME)
		legacy_path = os.path.join(config_folder, _LEGACY_USAGE_FILE_NAME)
		try:
			if os.path.exists(old_path):
				os.makedirs(os.path.dirname(self._path), exist_ok=True)
				shutil.move(old_path, self._path)
			elif os.path.exists(legacy_path):
				os.makedirs(os.path.dirname(self._path), exist_ok=True)
				shutil.copy2(legacy_path, self._path)
		except OSError:
			log.exception("BT-Batterytics: could not bring the saved data to the data folder")

@@@ END

@@@ PATCH 5/16 | addon/globalPlugins/btBatterytics/usage.py | Create the data folder before saving
@@@ OLD
		tmp_path = self._path + ".tmp"
		try:
			with open(tmp_path, "w", encoding="utf-8") as f:

@@@ NEW
		tmp_path = self._path + ".tmp"
		try:
			os.makedirs(os.path.dirname(self._path), exist_ok=True)
			with open(tmp_path, "w", encoding="utf-8") as f:

@@@ END

@@@ PATCH 6/16 | addon/globalPlugins/btBatterytics/usage.py | update(): collect the events of the scan
@@@ OLD
		now = time.time() if now is None else now
		changed = False
		with self._lock:
			for device in results:
				battery = device.battery

@@@ NEW
		now = time.time() if now is None else now
		changed = False
		# The devices recharged in this scan, for the detailed readings.
		events: dict[str, str] = {}
		with self._lock:
			for device in results:
				battery = device.battery

@@@ END

@@@ PATCH 7/16 | addon/globalPlugins/btBatterytics/usage.py | update(): note the recharge for the detailed readings
@@@ OLD
					# Clearly higher than the lowest level of this cycle: the device was recharged.
					recharged_at = now

@@@ NEW
					# Clearly higher than the lowest level of this cycle: the device was recharged.
					events[device.key] = "recharge"
					recharged_at = now

@@@ END

@@@ PATCH 8/16 | addon/globalPlugins/btBatterytics/usage.py | update(): write the detailed readings
@@@ OLD
			if self._prune_locked(now):
				changed = True
			if changed:
				self._save()

	def note_status(self, results) -> None:
@@@ NEW
			if self._prune_locked(now):
				changed = True
			if changed:
				self._save()
			ignored = {key for key, entry in self._data.items() if entry["ignored"]}
		# The detailed readings of the devices that are measured, when the setting is on (outside the lock).
		self.readings.record(results, now, events, ignored)

	def note_status(self, results) -> None:
@@@ END

@@@ PATCH 9/16 | addon/globalPlugins/btBatterytics/usage.py | Deleting a device deletes its detailed readings
@@@ OLD
		with self._lock:
			self._ranks.pop(key, None)
			if self._data.pop(key, None) is not None:
				self._save()

@@@ NEW
		with self._lock:
			self._ranks.pop(key, None)
			if self._data.pop(key, None) is not None:
				self._save()
		self.readings.delete(key)

@@@ END

@@@ PATCH 10/16 | addon/globalPlugins/btBatterytics/settings.py | Settings: import the readings log
@@@ OLD
from .sounds import _sounds_dir

@@@ NEW
from .readings import ReadingsLog, data_dir
from .sounds import _sounds_dir

@@@ END

@@@ PATCH 11/16 | addon/globalPlugins/btBatterytics/settings.py | Settings: threading and time for the clean-up
@@@ OLD
import os
import addonHandler

@@@ NEW
import os
import threading
import time
import addonHandler

@@@ END

@@@ PATCH 12/16 | addon/globalPlugins/btBatterytics/settings.py | Settings: configuration of the detailed readings
@@@ OLD
	"statsNoteColumnShown": "boolean(default=False)",

@@@ NEW
	"statsNoteColumnShown": "boolean(default=False)",
	"recordReadings": "boolean(default=False)",
	"readingsMaxDays": "integer(default=90, min=0, max=3650)",

@@@ END

@@@ PATCH 13/16 | addon/globalPlugins/btBatterytics/settings.py | Settings: controls of the detailed readings
@@@ OLD
		sHelper.addItem(maxDaysLabel)
		sHelper.addItem(self.historyMaxDaysSpinner)

@@@ NEW
		sHelper.addItem(maxDaysLabel)
		sHelper.addItem(self.historyMaxDaysSpinner)

		# --- Detailed readings group ---
		# Translators: label of a check box in the settings: the battery level of each device is written to a file of its own
		self.recordReadingsCheckbox = sHelper.addItem(
			wx.CheckBox(self, label=_("Record detailed battery r&eadings (a file for each device)")),
		)
		self.recordReadingsCheckbox.SetValue(config.conf["btBatterytics"]["recordReadings"])

		readingsDaysLabel = wx.StaticText(
			self,
			# Translators: label of a field in the settings: how long the detailed readings are kept
			label=_("Delete detailed readings &older than this many days (0 keeps them all):"),
		)
		self.readingsMaxDaysSpinner = wx.SpinCtrl(self, min=0, max=3650)
		self.readingsMaxDaysSpinner.SetValue(config.conf["btBatterytics"]["readingsMaxDays"])
		sHelper.addItem(readingsDaysLabel)
		sHelper.addItem(self.readingsMaxDaysSpinner)

		size = ReadingsLog.total_size()
		if size < 1024 * 1024:
			# Translators: a size in kilobytes, for example '12 KB'
			sizeText = _("{size} KB").format(size=round(size / 1024))
		else:
			# Translators: a size in megabytes, for example '1.5 MB'
			sizeText = _("{size} MB").format(size=f"{size / 1024 / 1024:.1f}")
		sHelper.addItem(
			# Translators: line in the settings. {size} is the size of the files of the detailed readings, e.g. '12 KB'
			wx.StaticText(self, label=_("Space used by the detailed readings: {size}").format(size=sizeText)),
		)

		# Translators: label of a button in the settings that opens the folder with the data of the add-on
		self.openDataFolderButton = sHelper.addItem(wx.Button(self, label=_("Open the data &folder...")))
		self.openDataFolderButton.Bind(wx.EVT_BUTTON, self.onOpenDataFolder)

@@@ END

@@@ PATCH 14/16 | addon/globalPlugins/btBatterytics/settings.py | Settings: open the data folder
@@@ OLD
	def onSave(self):

@@@ NEW
	def onOpenDataFolder(self, evt):
		"""Open the data folder (the records and the detailed readings) in the file explorer."""
		folder = data_dir()
		try:
			os.makedirs(folder, exist_ok=True)
			os.startfile(folder)
		except OSError:
			log.exception("BT-Batterytics: could not open the data folder")
			# Translators: spoken when the data folder of the add-on could not be opened
			ui.message(_("Failed to open the data folder."))

	def onSave(self):

@@@ END

@@@ PATCH 15/16 | addon/globalPlugins/btBatterytics/settings.py | Settings: save the detailed readings settings
@@@ OLD
		config.conf["btBatterytics"]["historyMaxDays"] = self.historyMaxDaysSpinner.GetValue()
		if UsageTracker.current is not None:
			UsageTracker.current.prune_history()

@@@ NEW
		config.conf["btBatterytics"]["historyMaxDays"] = self.historyMaxDaysSpinner.GetValue()
		config.conf["btBatterytics"]["recordReadings"] = self.recordReadingsCheckbox.GetValue()
		config.conf["btBatterytics"]["readingsMaxDays"] = self.readingsMaxDaysSpinner.GetValue()
		if UsageTracker.current is not None:
			UsageTracker.current.prune_history()
			# The files can be large: the old readings are deleted in the background.
			threading.Thread(
				target=UsageTracker.current.readings.prune,
				args=(time.time(),),
				daemon=True,
			).start()

@@@ END

@@@ PATCH 16/16 | addon/globalPlugins/btBatterytics/__init__.py | The background check also runs to record the readings
@@@ OLD
			conf["enableLowBatteryAlert"]
			or conf["enableUsageTracking"]

@@@ NEW
			conf["enableLowBatteryAlert"]
			or conf["enableUsageTracking"]
			or conf["recordReadings"]

@@@ END
