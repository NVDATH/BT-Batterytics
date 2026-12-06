# BT-Batterytics — sounds and speech of the alerts, dips of the reported level

Whole lines are replaced. File names are given without their folder. Within each file, apply in order. The patches apply on top of the previous ones (interval, mnemonics, estimates).

The changes to test_usage.py and test_alerts.py are for the tests. After the patches: `python scripts/sync_changelog.py`.

---

PATCH 1/22 — __init__.py

```text
old_str:

log = logHandler.log

new_str:

log = logHandler.log

# NVDA plays one wave file at a time and stops the one that is playing when another starts: the sounds of the
# alerts wait for each other.
_sound_lock = threading.Lock()
```

---

PATCH 2/22 — __init__.py

```text
old_str:

		self._notify(alerts)
		warnings = alerts["low_battery"] + alerts["case"]

new_str:

		warnings = alerts["low_battery"] + alerts["case"]
		# A window takes the focus, and NVDA cancels the speech that is being spoken when the focus changes.
		self._notify(alerts, delayed=bool(warnings))
```

---

PATCH 3/22 — __init__.py

```text
old_str:

	def _notify(self, alerts):

new_str:

	def _notify(self, alerts, delayed=False):
```

---

PATCH 4/22 — __init__.py

```text
old_str:

			ui.message("; ".join(text for event in events for text in alerts[event]))

new_str:

			text = "; ".join(text for event in events for text in alerts[event])
			log.debug(f"BT-Batterytics: speaking the alert{' (after the window)' if delayed else ''}: {text}")
			# After a window opens, a message that is not delayed is cancelled by the change of the focus.
			(ui.delayedMessage if delayed else ui.message)(text)
```

---

PATCH 5/22 — __init__.py

```text
old_str:

		for event in events:
			self._play_sound(event)

new_str:

		with _sound_lock:
			for event in events:
				log.debug(f"BT-Batterytics: playing the sound of the alert {event}")
				self._play_sound(event)
```

---

PATCH 6/22 — usage.py

```text
old_str:

							"last_obs": self._optional_number(entry.get("last_obs"), float),

new_str:

							"last_obs": self._optional_number(entry.get("last_obs"), float),
							"pending_min": self._optional_number(entry.get("pending_min"), int),
							"pending_at": self._optional_number(entry.get("pending_at"), float),
```

---

PATCH 7/22 — usage.py

```text
old_str:

		return min(orders) - 1 if orders else 0.0

new_str:

		return min(orders) - 1 if orders else 0.0

	@staticmethod
	def _lowest_level(entry: dict, battery: int, now: float) -> float | None:
		"""Take a reading of the battery level into account for the lowest level of the cycle.

		The level that Bluetooth devices report can dip for a moment and come back, for example 70, 60, 70.
		A level below the lowest one counts when it is read twice in a row (the lowest level is then the higher
		of the two), or when the device is recharged right after it. Returns the time at which the lowest
		level was first seen going down, or None if it did not go down.
		"""
		if battery >= entry["min_level"]:
			entry["pending_min"] = entry["pending_at"] = None
			return None
		if entry["pending_min"] is None:
			entry["pending_min"], entry["pending_at"] = battery, now
			return None
		confirmed = max(entry["pending_min"], battery)
		lowered_at = entry["pending_at"]
		entry["min_level"] = confirmed
		if battery < confirmed:
			entry["pending_min"], entry["pending_at"] = battery, now
		else:
			entry["pending_min"] = entry["pending_at"] = None
		return lowered_at
```

---

PATCH 8/22 — usage.py

```text
old_str:

							"note": "",

new_str:

							"note": "",
							"pending_min": None,
							"pending_at": None,
```

---

PATCH 9/22 — usage.py

```text
old_str:

						"charge_at": 0,
						"note": "",

new_str:

						"charge_at": 0,
						"note": "",
						"pending_min": None,
						"pending_at": None,
```

---

PATCH 10/22 — usage.py

```text
old_str:

				if battery >= entry["min_level"] + _USAGE_RECHARGE_RISE:

new_str:

				lowest = entry["min_level"]
				if entry["pending_min"] is not None:
					# A reading below the lowest level that is not confirmed yet: it counts for the recharge.
					lowest = min(lowest, entry["pending_min"])
				if battery >= lowest + _USAGE_RECHARGE_RISE:
					entry["min_level"] = lowest
```

---

PATCH 11/22 — usage.py

```text
old_str:

				else:
					if entry["elapsed"]:
						if battery < entry["min_level"]:
							# The level is only known when it is read, and Windows can show an old one for a
							# device that is away. So the cycle lasted at least until the level was seen dropping.
							if entry["cycle_start"] is None:
								entry["cycle_start"] = now
							entry["active"] = max(entry["active"], now - entry["cycle_start"])
					elif battery <= entry["level"]:
						entry["active"] += delta
					entry["min_level"] = min(entry["min_level"], battery)

new_str:

					entry["pending_min"] = entry["pending_at"] = None
				else:
					if not entry["elapsed"] and battery <= entry["level"]:
						entry["active"] += delta
					lowered_at = self._lowest_level(entry, battery, now)
					if entry["elapsed"] and lowered_at is not None:
						# The level is only known when it is read, and Windows can show an old one for a
						# device that is away. So the cycle lasted at least until the level was seen dropping.
						if entry["cycle_start"] is None:
							entry["cycle_start"] = now
						entry["active"] = max(entry["active"], lowered_at - entry["cycle_start"])
```

---

PATCH 12/22 — usage.py

```text
old_str:

			entry["cycle_start"] = time.time()
			if entry["level"] is not None:
				entry["min_level"] = entry["start_level"] = entry["level"]
			self._save()

new_str:

			entry["cycle_start"] = time.time()
			if entry["level"] is not None:
				entry["min_level"] = entry["start_level"] = entry["level"]
				entry["pending_min"] = entry["pending_at"] = None
			self._save()
```

---

PATCH 13/22 — usage.py

```text
old_str:

			entry["last_obs"] = None
			if entry["level"] is not None:
				entry["min_level"] = entry["start_level"] = entry["level"]
			self._save()

new_str:

			entry["last_obs"] = None
			if entry["level"] is not None:
				entry["min_level"] = entry["start_level"] = entry["level"]
				entry["pending_min"] = entry["pending_at"] = None
			self._save()
```

---

PATCH 14/22 — test_usage.py

```text
old_str:

	tracker.update([keyboard(95)], now=t0 + 36 * DAY)

new_str:

	# a lower level counts when it is read twice in a row: the monitor reads it again a few minutes later
	tracker.update([keyboard(95)], now=t0 + 36 * DAY)
	tracker.update([keyboard(95)], now=t0 + 36 * DAY + 300)
```

---

PATCH 15/22 — test_usage.py

```text
old_str:

	assert bt.stats._full_charge_seconds(record["secs"], 100, 78) == pytest.approx(20 * DAY * 100 / 22)

new_str:

	assert bt.stats._full_charge_seconds(record["secs"], 100, 78) == pytest.approx(20 * DAY * 100 / 22)


def test_a_dip_of_the_reported_level_is_not_the_lowest_level(bt, device):
	tracker = bt.usage.UsageTracker()
	t = 1_000_000.0
	for step, level in enumerate((100, 90, 90, 80, 80, 70, 80, 80, 80)):
		tracker.update([device(level)], now=t + step * 600)
	# 70 was read once and the level came back: the lowest level is 80
	assert tracker._data["AA"]["min_level"] == 80
	# read twice in a row, a lower level counts
	for step, level in enumerate((70, 70), start=9):
		tracker.update([device(level)], now=t + step * 600)
	assert tracker._data["AA"]["min_level"] == 70


def test_the_last_reading_before_a_recharge_is_the_lowest_level_of_the_cycle(bt, device):
	tracker = bt.usage.UsageTracker()
	t = 1_000_000.0
	for step, level in enumerate((100, 90, 90, 80, 80, 70, 100)):
		tracker.update([device(level)], now=t + step * 600)
	record = tracker._data["AA"]["history"][-1]
	assert (record["from"], record["to"]) == (100, 70)
	assert tracker._data["AA"]["min_level"] == 100 and tracker._data["AA"]["pending_min"] is None
```

---

PATCH 16/22 — test_alerts.py

```text
old_str:

	fakes = SimpleNamespace(spoken=[], sounds=[], beeps=[], answers=[], boxes=[])
	monkeypatch.setattr(package, "ui", SimpleNamespace(message=fakes.spoken.append))

new_str:

	fakes = SimpleNamespace(spoken=[], delayed=[], sounds=[], beeps=[], answers=[], boxes=[])
	def delayed_message(text, *args, **kwargs):
		fakes.delayed.append(text)
		fakes.spoken.append(text)

	monkeypatch.setattr(package, "ui", SimpleNamespace(message=fakes.spoken.append, delayedMessage=delayed_message))
```

---

PATCH 17/22 — test_alerts.py

```text
old_str:



def test_a_beep_replaces_a_missing_sound_file(bt, plugin, monkeypatch):

new_str:



def test_the_speech_of_an_alert_with_a_window_comes_after_the_window(bt, plugin):
	empty = {"level_drop": [], "connected": [], "disconnected": [], "case": []}
	plugin._show_alerts({**empty, "low_battery": ["Buds battery low: 20%"]})
	assert plugin.fakes.delayed == ["Buds battery low: 20%"] and plugin.fakes.boxes == ["Buds battery low: 20%"]
	# an alert without a window is spoken at once
	plugin.fakes.delayed.clear()
	plugin._show_alerts({**empty, "low_battery": [], "level_drop": ["Buds battery 40%"]})
	assert plugin.fakes.delayed == [] and plugin.fakes.spoken[-1] == "Buds battery 40%"


def test_the_sounds_wait_for_each_other(bt, plugin, monkeypatch):
	for name in bt.sounds._SOUND_FILES.values():
		(bt.folder / name).write_bytes(b"")
	monkeypatch.setattr(bt.package, "_sounds_dir", lambda: str(bt.folder))
	held = []

	def play(path, **kwargs):
		held.append(bt.package._sound_lock.locked())

	monkeypatch.setattr(bt.package, "nvwave", SimpleNamespace(playWaveFile=play))
	bt.conf["alertSpeech"] = False
	bt.conf["alertCustomSound"] = True
	plugin._notify({"low_battery": ["a"], "level_drop": ["b"], "connected": [], "disconnected": [], "case": []})
	assert held == [True, True]
	assert not bt.package._sound_lock.locked()


def test_a_beep_replaces_a_missing_sound_file(bt, plugin, monkeypatch):
```

---

PATCH 18/22 — readme.md

```text
old_str:

- The time of a cycle runs from the recharge to the last moment when the battery level was seen dropping. It does not run until the next time you check, because the level is only known when it is read, and Windows can show an old level for a device that is not connected.

new_str:

- The time of a cycle runs from the recharge to the last moment when the battery level was seen dropping. A lower level counts when it is read twice in a row, which the background check does within minutes. It does not run until the next time you check, because the level is only known when it is read, and Windows can show an old level for a device that is not connected.
```

---

PATCH 19/22 — readme.md

```text
old_str:

Devices are listed in the same order as in the spoken report: connected, unknown, disconnected, then by name. Devices that were not in the latest scan come last.

new_str:

Devices are listed in the same order as in the spoken report: connected, unknown, disconnected, then by name. Devices that were not in the latest scan come last.

### The level in the report and in the statistics

The report of the hotkey scans the devices when you press it, so it gives the level that Windows reports now. The statistics show something else, and they are a picture of the moment when the window was opened (F5 scans again):

- The Battery column of the cycles is the level at the start of the cycle and the lowest level of the cycle. It is not the level now, so it can be lower than the report.
- A device that is disconnected, or whose measurement is turned off, keeps the last level that was read.
```

---

PATCH 20/22 — readme.md

```text
old_str:

- **Battery** — Battery level at the start of the cycle and the lowest level reached, for example "100% to 23%".

new_str:

- **Battery** — Battery level at the start of the cycle and the lowest level reached, for example "100% to 23%". The lowest level counts when it is read twice in a row, or just before a recharge: some devices report a dip that comes back at once, for example 70%, 60%, 70%, and it is not counted.
```

---

PATCH 21/22 — readme.md

```text
old_str:

The alert methods: speech says, for example, "device name connected" or "device name battery 80%"; the double beep is the same for all alerts; the sound of the alert is a .wav file in the `sounds` folder of the add-on (next to the `globalPlugins` folder). Use **Browse sound folder...** in the settings to open it, and replace a file to change a sound. If a file is missing, a beep is played instead. When several alerts come together, their sounds play one after another. The files:

new_str:

The alert methods: speech says, for example, "device name connected" or "device name battery 80%"; the double beep is the same for all alerts; the sound of the alert is a .wav file in the `sounds` folder of the add-on (next to the `globalPlugins` folder). Use **Browse sound folder...** in the settings to open it, and replace a file to change a sound. If a file is missing, a beep is played instead. When several alerts come together, their sounds play one after another. The speech and the sounds are given separately: NVDA cancels a speech when you press a key or when a window takes the focus, so you can hear the sound only. The speech of an alert with a window is given just after the window opens. If a sound is not played, or is played without the speech, look in the NVDA log: with the logging level Debug, each alert adds a line that starts with BT-Batterytics, and a sound that NVDA could not play adds a line about the wave file. The files:
```

---

PATCH 22/22 — changelog.md

```text
old_str:

- The estimates are steadier: the cycle in progress is estimated only after the battery went down by 20 points (10 for the finished cycles), and the full charge estimate and the trend count each cycle in proportion to the battery points it used.

new_str:

- The estimates are steadier: the cycle in progress is estimated only after the battery went down by 20 points (10 for the finished cycles), and the full charge estimate and the trend count each cycle in proportion to the battery points it used.
- The sounds of alerts that come close wait for each other, and the speech of an alert that opens a window is given after the window, so that the window does not cancel it. With the logging level Debug, each alert adds a line to the NVDA log.
- A dip of the reported level that comes back at once (for example 70%, 60%, 70%) no longer counts as the lowest level of the cycle: a lower level counts when it is read twice in a row, or just before a recharge.
```
