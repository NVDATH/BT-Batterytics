# BT-Batterytics 1.1.0 — manual cycles and cycle notes

Apply to the package of the add-on (addon/globalPlugins/btBatterytics/), the tests, the readme, the changelog and buildVars.py. Within each file, apply in order. Each `old_str` matched exactly once at its turn.

After the patches: run `python scripts/sync_changelog.py` (it copies the 1.1.0 changelog into buildVars.py), then `uv run prek run --all-files`.

The patch with an empty `new_str` removes the fixture that moved to `tests/conftest.py`. The file `tests/test_notes_and_cycle_order.py` is new (NEW FILE, attached separately).

---

PATCH 1/26 — addon/globalPlugins/btBatterytics/usage.py — Load: the note of a cycle

```text
old_str:

										"elapsed": bool(record.get("elapsed", False)),

new_str:

										"elapsed": bool(record.get("elapsed", False)),
										"note": str(record.get("note") or ""),
```

---

PATCH 2/26 — addon/globalPlugins/btBatterytics/usage.py — Load: the note of the cycle in progress

```text
old_str:

							"charge_at": min(

new_str:

							"note": str(entry.get("note") or ""),
							"charge_at": min(
```

---

PATCH 3/26 — addon/globalPlugins/btBatterytics/usage.py — New entry (made known): note

```text
old_str:

							"last_obs": None,
							"charge_at": 0,

new_str:

							"last_obs": None,
							"charge_at": 0,
							"note": "",
```

---

PATCH 4/26 — addon/globalPlugins/btBatterytics/usage.py — New entry (first seen): note

```text
old_str:

						"last_obs": now,
						"charge_at": 0,

new_str:

						"last_obs": now,
						"charge_at": 0,
						"note": "",
```

---

PATCH 5/26 — addon/globalPlugins/btBatterytics/usage.py — A finished cycle keeps the note of the cycle in progress

```text
old_str:

								"end": recharged_at,
								"elapsed": entry["elapsed"],

new_str:

								"end": recharged_at,
								"elapsed": entry["elapsed"],
								"note": entry["note"],
```

---

PATCH 6/26 — addon/globalPlugins/btBatterytics/usage.py — The next cycle starts without a note

```text
old_str:

					entry["cycle_start"] = recharged_at

new_str:

					entry["cycle_start"] = recharged_at
					entry["note"] = ""
```

---

PATCH 7/26 — addon/globalPlugins/btBatterytics/usage.py — Snapshot: note of the cycle in progress

```text
old_str:

						"charge_at": entry["charge_at"],

new_str:

						"charge_at": entry["charge_at"],
						"note": entry["note"],
```

---

PATCH 8/26 — addon/globalPlugins/btBatterytics/usage.py — Tracker: manual order of the cycles of every device, and notes

```text
old_str:

	def delete_device(self, key: str) -> None:

new_str:

	def set_cycle_orders(self, orders) -> None:
		"""The manual order of the finished cycles of several devices: {device key: cycle numbers}."""
		with self._lock:
			for key, numbers in orders.items():
				entry = self._data.get(key)
				if entry is None:
					continue
				for position, number in enumerate(numbers):
					if 1 <= number <= len(entry["history"]):
						entry["history"][number - 1]["pos"] = float(position)
			self._save()

	def set_note(self, key: str, number: int | None, note: str) -> None:
		"""The note of a cycle of a device. The number is the cycle number shown, None for the cycle in progress."""
		with self._lock:
			entry = self._data.get(key)
			if entry is None:
				return
			if number is None:
				entry["note"] = note
			elif 1 <= number <= len(entry["history"]):
				entry["history"][number - 1]["note"] = note
			else:
				return
			self._save()

	def delete_device(self, key: str) -> None:
```

---

PATCH 9/26 — addon/globalPlugins/btBatterytics/stats.py — Cycle columns: the note

```text
old_str:

		("basis", _("Time counted"), 120),
	)

new_str:

		("basis", _("Time counted"), 120),
		# Translators: column header of the cycle list: the note that the user wrote for the cycle
		("note", _("Note"), 240),
	)
```

---

PATCH 10/26 — addon/globalPlugins/btBatterytics/stats.py — The note column is hidden until it is needed

```text
old_str:

_DEFAULT_HIDDEN_COLUMNS = _CASE_COLUMNS + ("basis",)

new_str:

_DEFAULT_HIDDEN_COLUMNS = _CASE_COLUMNS + ("basis", "note")
```

---

PATCH 11/26 — addon/globalPlugins/btBatterytics/stats.py — Cycle row: the note (cycle in progress)

```text
old_str:

				_describe_basis(current["elapsed"]),
			),

new_str:

				_describe_basis(current["elapsed"]),
				current["note"],
			),
```

---

PATCH 12/26 — addon/globalPlugins/btBatterytics/stats.py — Cycle row: the note (finished cycle)

```text
old_str:

						_describe_basis(bool(record.get("elapsed", False))),
					),

new_str:

						_describe_basis(bool(record.get("elapsed", False))),
						record.get("note", ""),
					),
```

---

PATCH 13/26 — addon/globalPlugins/btBatterytics/settings.py — Settings: the note column was shown

```text
old_str:

	"statsBasisColumnShown": "boolean(default=False)",

new_str:

	"statsBasisColumnShown": "boolean(default=False)",
	"statsNoteColumnShown": "boolean(default=False)",
```

---

PATCH 14/26 — addon/globalPlugins/btBatterytics/statswindow.py — Move a cycle whatever the sort of the cycles

```text
old_str:

	def _moveRow(self, statsList, step):
		"""Control+Shift+Up or Down: move the device of the current row, or a finished cycle of a device.

		A device is moved by its row of the summary list, or by its cycle in progress in the cycle list. A finished
		cycle is moved among the finished cycles of its device. Each needs the manual sort.
		"""
		tracker = UsageTracker.current
		key = statsList.focusedKey()
		if tracker is None or key is None:
			return
		deviceKey, number = key
		if statsList is self.cyclesList and number is not None:
			if self._cycleSort != "manual":
				# Translators: spoken when trying to move a cycle without the manual sort
				ui.message(_("To move cycles, choose Manual in the Sort menu, under Cycles by"))
				return
			order = [row.key[1] for row in self._blocksByKey[deviceKey][2]]
			position = order.index(number)
		else:
			if self._deviceSort != "manual":
				# Translators: spoken when trying to move a device without the manual sort
				ui.message(_("To move devices, choose Manual in the Sort menu, under Devices by"))
				return
			order = [rowKey[0] for rowKey in self._summaryOrder]
			position = order.index(deviceKey)
		target = position + step
		if not 0 <= target < len(order):
			# The row is already at the end of its list.
			tones.beep(220, 60)
			return
		order[position], order[target] = order[target], order[position]
		if statsList is self.cyclesList and number is not None:
			tracker.set_cycle_order(deviceKey, order)
		else:
			tracker.set_device_order(order)
		self._reload()
		ui.message(_("{number} of {total}").format(number=target + 1, total=len(order)))

new_str:

	def _cycleOrders(self):
		"""The finished cycles of every device in the order that is shown: {device key: cycle numbers}."""
		return {deviceKey: [row.key[1] for row in block[2]] for deviceKey, block in self._blocksByKey.items()}

	def _startManualCycles(self, tracker):
		"""Make the sort of the cycles manual, starting from the order that is shown for every device."""
		tracker.set_cycle_orders(self._cycleOrders())
		self._cycleSort = "manual"
		config.conf["btBatterytics"]["statsSortCycles"] = "manual"

	def _moveRow(self, statsList, step):
		"""Control+Shift+Up or Down: move the device of the current row, or a finished cycle of a device.

		A device is moved by its row of the summary list, or by its cycle in progress in the cycle list, and it
		needs the manual sort of the devices. A finished cycle is moved among the finished cycles of its device
		whatever the sort of the cycles: the sort becomes manual, and keeps the order that was shown.
		"""
		tracker = UsageTracker.current
		key = statsList.focusedKey()
		if tracker is None or key is None:
			return
		deviceKey, number = key
		movesCycle = statsList is self.cyclesList and number is not None
		if movesCycle:
			order = [row.key[1] for row in self._blocksByKey[deviceKey][2]]
			position = order.index(number)
		else:
			if self._deviceSort != "manual":
				# Translators: spoken when trying to move a device without the manual sort
				ui.message(_("To move devices, choose Manual in the Sort menu, under Devices by"))
				return
			order = [rowKey[0] for rowKey in self._summaryOrder]
			position = order.index(deviceKey)
		target = position + step
		if not 0 <= target < len(order):
			# The row is already at the end of its list.
			tones.beep(220, 60)
			return
		switched = movesCycle and self._cycleSort != "manual"
		if switched:
			self._startManualCycles(tracker)
		order[position], order[target] = order[target], order[position]
		if movesCycle:
			tracker.set_cycle_order(deviceKey, order)
		else:
			tracker.set_device_order(order)
		self._reload()
		message = _("{number} of {total}").format(number=target + 1, total=len(order))
		if switched:
			# Translators: spoken before the position of a cycle, when moving it made the sort of the cycles manual
			message = _("Cycles sorted manually. {position}").format(position=message)
		ui.message(message)

	def _editNote(self, statsList):
		"""Ask for the note of the cycle of the current row of the cycle list. An empty note removes it."""
		tracker = UsageTracker.current
		key = statsList.focusedKey()
		if tracker is None or statsList is not self.cyclesList or key is None or key[0] not in self._deviceInfo:
			return
		deviceKey, number = key
		noteColumn = [columnId for columnId, label in self._cycleTextColumns].index("note")
		name = self._deviceNames[deviceKey]
		if number is None:
			# Translators: question when writing the note of the cycle in progress. {name} is the name of the device.
			question = _("Note for the cycle in progress of {name} (leave empty to remove the note):")
		else:
			# Translators: question when writing the note of a finished cycle. {number} is the number of the cycle
			# and {name} the name of the device.
			question = _("Note for cycle {number} of {name} (leave empty to remove the note):")
		with wx.TextEntryDialog(
			self,
			question.format(number=number, name=name),
			# Translators: title of the dialog to write the note of a cycle in the statistics
			_("Cycle note"),
			value=self._cycleRowsByKey[key].text[noteColumn],
		) as dialog:
			if dialog.ShowModal() != wx.ID_OK:
				return
			note = dialog.GetValue().strip()
		tracker.set_note(deviceKey, number, note)
		if note:
			self._showNoteColumn()
		self._reload()
		# Translators: spoken after the note of a cycle was saved or removed in the statistics
		ui.message(_("Note saved") if note else _("Note removed"))

	def _showNoteColumn(self):
		"""The first time a note is written, add the column of the notes to the cycle list."""
		section = config.conf["btBatterytics"]
		if section["statsNoteColumnShown"]:
			return
		section["statsNoteColumnShown"] = True
		ids = _visible_columns("statsCycleColumns", _cycle_columns())
		if "note" not in ids:
			ids.append("note")
		section["statsCycleColumns"] = ",".join(ids)
		self.cyclesList.setVisible(ids)

	def _toggleDevice(self):
```

---

PATCH 15/26 — addon/globalPlugins/btBatterytics/statswindow.py — Choosing Manual for the cycles keeps the order in use

```text
old_str:

		if attribute == "_deviceSort" and key == "manual" and tracker is not None:
			# The manual order starts from the order that was in use.
			tracker.init_manual_order([deviceKey for deviceKey, number in self._summaryOrder])
			self._reload()

new_str:

		if attribute == "_deviceSort" and key == "manual" and tracker is not None:
			# The manual order starts from the order that was in use.
			tracker.init_manual_order([deviceKey for deviceKey, number in self._summaryOrder])
			self._reload()
		elif attribute == "_cycleSort" and key == "manual" and tracker is not None:
			# The same for the cycles: the order that is shown becomes the order of the user.
			self._startManualCycles(tracker)
			self._reload()
```

---

PATCH 16/26 — addon/globalPlugins/btBatterytics/statswindow.py — Context menu: a finished cycle can always be moved

```text
old_str:

		# The row moves only with the manual sort of its kind (devices, or the finished cycles of a device).
		cycleRow = statsList is self.cyclesList and key is not None and key[1] is not None
		if key is not None and (self._cycleSort if cycleRow else self._deviceSort) == "manual":

new_str:

		# A finished cycle can always be moved. A device moves only with the manual sort of the devices.
		cycleRow = statsList is self.cyclesList and key is not None and key[1] is not None
		if key is not None and (cycleRow or self._deviceSort == "manual"):
```

---

PATCH 17/26 — addon/globalPlugins/btBatterytics/statswindow.py — Context menu: cycle note

```text
old_str:

		copyRowItem = menu.Append(wx.ID_ANY, _("Copy &row\tCtrl+C"))

new_str:

		if statsList is self.cyclesList and key is not None:
			# Translators: item of the context menu of the cycle list, followed by its key
			noteItem = menu.Append(wx.ID_ANY, _("Cycle &note...\tCtrl+Shift+N"))
			self.Bind(wx.EVT_MENU, lambda e: self._editNote(statsList), noteItem)
		copyRowItem = menu.Append(wx.ID_ANY, _("Copy &row\tCtrl+C"))
```

---

PATCH 18/26 — addon/globalPlugins/btBatterytics/statswindow.py — Key: Control+Shift+N writes a note

```text
old_str:

		elif control and evt.ShiftDown() and keyCode == ord("R"):

new_str:

		elif control and evt.ShiftDown() and keyCode == ord("N"):
			self._editNote(statsList)
		elif control and evt.ShiftDown() and keyCode == ord("R"):
```

---

PATCH 19/26 — tests/conftest.py — Tests: the window fixture is shared

```text
old_str:

@pytest.fixture()
def device(bt):

new_str:

class _List:
	"""A list of the statistics window that only knows its current row."""

	def __init__(self, key):
		self.key = key

	def focusedKey(self):
		return self.key


@pytest.fixture()
def window(bt, device, monkeypatch):
	"""A statistics window without a screen: only what moving a row or a list needs."""
	tracker = bt.usage.UsageTracker()
	seen = []
	for key, name in (("A1", "Alpha"), ("B2", "Beta"), ("C3", "Gamma")):
		seen.append(device(80, key=key, name=name))
		tracker.update(list(seen), now=1e6, count=False)
	messages = []
	monkeypatch.setattr(bt.statswindow, "ui", SimpleNamespace(message=messages.append))
	beeps = []
	monkeypatch.setattr(bt.statswindow, "tones", SimpleNamespace(beep=lambda *args: beeps.append(args)))
	dialog = object.__new__(bt.statswindow.UsageStatsDialog)
	dialog._deviceSort = dialog._cycleSort = "manual"

	def reload():
		devices = bt.stats._sort_devices(tracker.get_rows(), dialog._deviceSort)
		dialog._summaryOrder = [(key, None) for key, history, current in devices]
		blocks = bt.stats._build_usage_cycle_blocks(devices, dialog._cycleSort)
		dialog._blocksByKey = {block[0]: block for block in blocks}
		dialog._cycleRowsByKey = {row.key: row for block in blocks for row in (block[1], *block[2])}
		dialog._cycleTextColumns = [(column[0], column[1]) for column in bt.stats._cycle_columns() if column[0] != "state"]
		dialog._deviceInfo = {key: current for key, history, current in devices}
		dialog._deviceNames = {key: current["name"] for key, history, current in devices}

	dialog._reload = reload
	dialog.summaryList = _List(None)
	dialog.cyclesList = _List(None)
	reload()
	return SimpleNamespace(dialog=dialog, tracker=tracker, messages=messages, beeps=beeps)


@pytest.fixture()
def device(bt):
```

---

PATCH 20/26 — tests/test_stats.py — Tests: remove the window fixture that moved to conftest

```text
old_str:

class _List:
	def __init__(self, key):
		self.key = key

	def focusedKey(self):
		return self.key


@pytest.fixture()
def window(bt, device, monkeypatch):
	"""A statistics window without a screen: only what moving a row or a list needs."""
	tracker = bt.usage.UsageTracker()
	seen = []
	for key, name in (("A1", "Alpha"), ("B2", "Beta"), ("C3", "Gamma")):
		seen.append(device(80, key=key, name=name))
		tracker.update(list(seen), now=1e6, count=False)
	messages = []
	monkeypatch.setattr(bt.statswindow, "ui", SimpleNamespace(message=messages.append))
	beeps = []
	monkeypatch.setattr(bt.statswindow, "tones", SimpleNamespace(beep=lambda *args: beeps.append(args)))
	dialog = object.__new__(bt.statswindow.UsageStatsDialog)
	dialog._deviceSort = dialog._cycleSort = "manual"

	def reload():
		devices = bt.stats._sort_devices(tracker.get_rows(), dialog._deviceSort)
		dialog._summaryOrder = [(key, None) for key, history, current in devices]
		blocks = bt.stats._build_usage_cycle_blocks(devices, dialog._cycleSort)
		dialog._blocksByKey = {block[0]: block for block in blocks}

	dialog._reload = reload
	dialog.summaryList = _List(None)
	dialog.cyclesList = _List(None)
	reload()
	return SimpleNamespace(dialog=dialog, tracker=tracker, messages=messages, beeps=beeps)

new_str:


```

---

PATCH 21/26 — readme.md — Readme: moving rows and cycles

```text
old_str:

**Control+Shift+Up** and **Control+Shift+Down**. It needs the manual sort: choose Manual in the Sort menu, under Devices by to move devices, and under Cycles by to move cycles. The first time you choose Manual for the devices, the order that was in use becomes your order.

- In the summary list, and on the row of the cycle in progress in the cycle list, the keys move the device, with all its rows.
- On a finished cycle of an expanded device, the keys move that cycle among the finished cycles of the device.

new_str:

**Control+Shift+Up** and **Control+Shift+Down**.

- In the summary list, and on the row of the cycle in progress in the cycle list, the keys move the device, with all its rows. This needs the manual sort of the devices: choose Manual in the Sort menu, under Devices by. The first time you choose it, the order that was in use becomes your order.
- On a finished cycle of an expanded device, the keys move that cycle among the finished cycles of the device, whatever the sort of the cycles. The sort of the cycles becomes Manual by itself, and keeps the order that was shown, for every device. Choosing Manual under Cycles by in the Sort menu does the same.
```

---

PATCH 22/26 — readme.md — Readme: cycle notes

```text
old_str:

### Choose columns

new_str:

### Cycle note

**Control+Shift+N** on a row of the cycle list, or **Cycle note...** in the context menu, writes a note for the cycle: for example, "new battery", "used a lot with the screen on" or "firmware updated". The note of an existing cycle is shown to be changed, and an empty note removes it. The note of the cycle in progress goes with the cycle when it finishes. A cycle that is too short to be saved (less than 30 minutes) loses its note. The notes are shown in the Note column of the cycle list, which is added the first time you write a note, and you can hide it. They are copied and exported with the other columns.

### Choose columns
```

---

PATCH 23/26 — readme.md — Readme: the note column

```text
old_str:

- **Time counted** — Whether the time of the cycle is connected time or elapsed time (see Devices That Are Not Always Connected). This column is added the first time you count elapsed time, and you can hide it.

new_str:

- **Time counted** — Whether the time of the cycle is connected time or elapsed time (see Devices That Are Not Always Connected). This column is added the first time you count elapsed time, and you can hide it.
- **Note** — The note that you wrote for the cycle (see Cycle note). This column is added the first time you write a note, and you can hide it.
```

---

PATCH 24/26 — changelog.md — Changelog: version 1.1.0

```text
old_str:

## 1.0.0

new_str:

## 1.1.0

- A finished cycle can be moved with Control+Shift+Up and Control+Shift+Down whatever the sort of the cycles. The sort becomes Manual by itself and keeps the order that was shown, for every device. Choosing Manual in the Sort menu also keeps the order in use for the cycles. Devices still need the manual sort of the devices.
- Notes for cycles: Cycle note... in the context menu of the cycle list, or Control+Shift+N, writes a note for a finished cycle or for the cycle in progress. The notes are shown in a new Note column, which is added the first time a note is written, and they are copied and exported with the other columns.

## 1.0.0
```

---

PATCH 25/26 — buildVars.py — Version 1.1.0

```text
old_str:

	addon_version="1.0.0",

new_str:

	addon_version="1.1.0",
```

---

PATCH 26/26 — buildVars.py — Add-on description: notes

```text
old_str:

		"time left now. You can give devices names of your own, sort the lists and choose their "

new_str:

		"time left now. You can give devices names of your own, write a note for each cycle, sort the "
		"lists and choose their "
```
