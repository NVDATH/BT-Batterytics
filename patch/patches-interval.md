# BT-Batterytics — interval of the background check (setting)

File names are given without their folder. Within each file, apply in order.

Patch 1: if you changed the number of the interval in your copy (for example to 3), write your line in `old_str`: `_MONITOR_INTERVAL_MS = 3 * 60 * 1000`. The patches 2 to 4 do not depend on the number.

The patch of test_alerts.py is only for the tests. After the patches: `python scripts/sync_changelog.py`.

---

PATCH 1/12 — __init__.py — The interval of the background check comes from the settings

```text
old_str:

# Low battery monitor interval: 5 minutes
_MONITOR_INTERVAL_MS = 5 * 60 * 1000

new_str:

def _monitor_interval_ms() -> int:
	"""How often the battery levels are checked in the background: the interval of the settings."""
	return config.conf["btBatterytics"]["monitorMinutes"] * 60 * 1000
```

---

PATCH 2/12 — __init__.py — Start the monitor with the interval of the settings

```text
old_str:

		self._monitor_timer = wx.CallLater(_MONITOR_INTERVAL_MS, self._monitor_tick)

new_str:

		self._monitor_timer = wx.CallLater(_monitor_interval_ms(), self._monitor_tick)
```

---

PATCH 3/12 — __init__.py — The tick uses the interval of the settings

```text
old_str:

		interval = conf["connectionCheckSeconds"] * 1000 if watch_connections else _MONITOR_INTERVAL_MS

new_str:

		interval = conf["connectionCheckSeconds"] * 1000 if watch_connections else _monitor_interval_ms()
```

---

PATCH 4/12 — __init__.py — The slow checks use the interval of the settings

```text
old_str:

		if time.monotonic() - self._last_slow_check >= _MONITOR_INTERVAL_MS / 1000 - 1:

new_str:

		if time.monotonic() - self._last_slow_check >= _monitor_interval_ms() / 1000 - 1:
```

---

PATCH 5/12 — settings.py — Settings: the interval of the background check

```text
old_str:

	"connectionCheckSeconds": "integer(default=15, min=5, max=300)",

new_str:

	"monitorMinutes": "integer(default=5, min=1, max=10)",
	"connectionCheckSeconds": "integer(default=15, min=5, max=300)",
```

---

PATCH 6/12 — settings.py — Settings panel: the interval of the background check

```text
old_str:

		checkSecondsLabel = wx.StaticText(

new_str:

		minutesLabel = wx.StaticText(
			self,
			# Translators: label of a field in the settings: how often the battery levels are checked in the background
			label=_("Check battery levels in the background every this many mi&nutes:"),
		)
		self.monitorMinutesSpinner = wx.SpinCtrl(self, min=1, max=10)
		self.monitorMinutesSpinner.SetValue(config.conf["btBatterytics"]["monitorMinutes"])
		sHelper.addItem(minutesLabel)
		sHelper.addItem(self.monitorMinutesSpinner)

		checkSecondsLabel = wx.StaticText(
```

---

PATCH 7/12 — settings.py — Settings panel: save the interval

```text
old_str:

		config.conf["btBatterytics"]["connectionCheckSeconds"] = self.connectionCheckSpinner.GetValue()

new_str:

		config.conf["btBatterytics"]["monitorMinutes"] = self.monitorMinutesSpinner.GetValue()
		config.conf["btBatterytics"]["connectionCheckSeconds"] = self.connectionCheckSpinner.GetValue()
```

---

PATCH 8/12 — test_alerts.py — Test: the background check follows the interval of the settings

```text
old_str:

def test_the_report_tells_the_time_since_the_last_recharge_of_a_device_that_counts_elapsed_time(

new_str:

def test_the_background_check_follows_the_interval_of_the_settings(bt, plugin, monkeypatch):
	bt.conf["monitorMinutes"] = 3
	assert bt.package._monitor_interval_ms() == 3 * 60 * 1000
	delays = []
	monkeypatch.setattr(bt.package, "wx", SimpleNamespace(CallLater=lambda delay, *args: delays.append(delay)))
	monkeypatch.setattr(bt.package, "collect_bluetooth_battery", lambda: [])
	plugin._monitor_tick()
	assert delays == [3 * 60 * 1000]


def test_the_report_tells_the_time_since_the_last_recharge_of_a_device_that_counts_elapsed_time(
```

---

PATCH 9/12 — readme.md — Readme: the setting

```text
old_str:

- **Check for device connection changes every this many seconds** — From 5 to 300, 15 by default. Used only while a device has a connect or disconnect alert.

new_str:

- **Check battery levels in the background every this many minutes** — From 1 to 10, 5 by default. It is how often the alerts, the connection time and the statistics are updated while the add-on works in the background.
- **Check for device connection changes every this many seconds** — From 5 to 300, 15 by default. Used only while a device has a connect or disconnect alert.
```

---

PATCH 10/12 — readme.md — Readme: the background monitor

```text
old_str:

When the low battery alert, the connection time tracking or an alert of a device is enabled, the add-on checks battery levels in the background every 5 minutes. While a device has a connect or disconnect alert, the connections are checked more often (every few seconds, see the settings), and the rest is still done every 5 minutes.

new_str:

When the low battery alert, the connection time tracking or an alert of a device is enabled, the add-on checks battery levels in the background every few minutes (5 by default, see the settings). While a device has a connect or disconnect alert, the connections are checked more often (every few seconds, see the settings), and the rest is still done at the slower pace.
```

---

PATCH 11/12 — changelog.md — Changelog: the setting

```text
old_str:

- Notes for cycles: Cycle note... in the context menu of the cycle list, or Control+Shift+N, writes a note for a finished cycle or for the cycle in progress. The notes are shown in a new Note column, which is added the first time a note is written, and they are copied and exported with the other columns.

new_str:

- Notes for cycles: Cycle note... in the context menu of the cycle list, or Control+Shift+N, writes a note for a finished cycle or for the cycle in progress. The notes are shown in a new Note column, which is added the first time a note is written, and they are copied and exported with the other columns.
- The interval of the background check of the battery levels can be set in the settings, from 1 to 10 minutes (5 by default).
```

---

PATCH 12/12 — buildVars.py — Add-on description: the interval

```text
old_str:

		"shows a warning dialog. A background check runs every five minutes, and more often while "

new_str:

		"shows a warning dialog. A background check runs every few minutes, which you can set, and "
		"more often while "
```
