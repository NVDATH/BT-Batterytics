# Patch: version 2.0.0 (changelog, readme and buildVars)

Files to open before applying: readme.md, changelog.md, buildVars.py

@@@ PATCH 1/16 | changelog.md | Version 2.0.0 brings together 1.1.0 and the later changes
@@@ OLD
## 1.1.0

- A recharge is now detected when the battery rises at least 22 points above the lowest level of the cycle (it was 15), so that a level that jumps up by 20 points for a while and comes back does not split a cycle in two.
- Export: Control+E exports the current device and Control+Shift+E all the rows of the list. The Export menu opens with the choice of the key checked, and the current device is the default in the context menu.

- A finished cycle can be moved with Control+Shift+Up and Control+Shift+Down whatever the sort of the cycles. The sort becomes Manual by itself and keeps the order that was shown, for every device. Choosing Manual in the Sort menu also keeps the order in use for the cycles. Devices still need the manual sort of the devices.
- Notes for cycles: Cycle note... in the context menu of the cycle list, or Control+Shift+N, writes a note for a finished cycle or for the cycle in progress. The notes are shown in a new Note column, which is added the first time a note is written, and they are copied and exported with the other columns.
- The interval of the background check of the battery levels can be set in the settings, from 1 to 10 minutes (5 by default).
- The estimates are steadier: the cycle in progress is estimated only after the battery went down by 20 points (10 for the finished cycles), and the full charge estimate and the trend count each cycle in proportion to the battery points it used.
- The sounds of alerts that come close wait for each other, and the speech of an alert that opens a window is given after the window, so that the window does not cancel it. With the logging level Debug, each alert adds a line to the NVDA log.
- A dip of the reported level that comes back at once (for example 70%, 60%, 70%) no longer counts as the lowest level of the cycle: a lower level counts when it is read twice in a row, or just before a recharge.
@@@ NEW
## 2.0.0

This version brings together everything since 1.0.0: a data folder, optional detailed readings, the audio volume of the devices, notes at the end of the exports, a faster report, and many improvements of the statistics window.

### Data and detailed readings

- All the data is now in a folder of its own, `btBatterytics`, in the NVDA configuration folder. The records file of version 1.0.0 is moved into it (as `usage.json`) the first time the add-on runs. The file saved under the former name of the add-on is still copied, and left as it is.
- Optional detailed readings (off by default): the battery level of each device is written to a file of its own, in JSON Lines, in the `readings` folder. The file is named after the device as you see it (the name you gave it, else the name Windows gave), and follows the device when it is renamed. A line is written when the level or the connection status changes, when a recharge is detected, or after half an hour with no change, so the files stay small. Readings older than a number of days are deleted (90 by default, 0 keeps them all). Deleting a device in the statistics deletes its file too.
- The settings have a check box for the readings, the number of days, the space the readings use, and a button that opens the data folder.

### Audio volume

- The volume of the audio output of each device (headphones, speakers) and whether it is muted are read in the background and matched to the device by its name. Nothing has to be installed: NVDA brings what is needed.
- A new option, Show the audio volume of devices, says the volume in the report (off by default).
- The average volume of each cycle is kept, and shown in the new Volume (avg) column of both statistics lists. The lowest and the highest volume of each cycle are kept for the exports with detailed values. The detailed readings hold the volume and the mute state too.

### Statistics and exports

- Exports end with notes that explain how the values were measured and what they cannot tell, so that the people and the AI tools that analyse them know the conditions. They can be turned off in the Export menu (Include notes about the values).
- Export: Control+E exports the current device and Control+Shift+E all the rows of the list. The Export menu opens with the choice of the key checked, and the current device is the default in the context menu.
- A recharge is now detected when the battery rises at least 22 points above the lowest level of the cycle (it was 15), so that a level that jumps up by 20 points for a while and comes back does not split a cycle in two.
- A finished cycle can be moved with Control+Shift+Up and Control+Shift+Down whatever the sort of the cycles. The sort becomes Manual by itself and keeps the order that was shown, for every device. Choosing Manual in the Sort menu also keeps the order in use for the cycles. Devices still need the manual sort of the devices.
- Notes for cycles: Cycle note... in the context menu of the cycle list, or Control+Shift+N, writes a note for a finished cycle or for the cycle in progress. The notes are shown in a new Note column, which is added the first time a note is written, and they are copied and exported with the other columns.
- The estimates are steadier: the cycle in progress is estimated only after the battery went down by 20 points (10 for the finished cycles), and the full charge estimate and the trend count each cycle in proportion to the battery points it used.
- A dip of the reported level that comes back at once (for example 70%, 60%, 70%) no longer counts as the lowest level of the cycle: a lower level counts when it is read twice in a row, or just before a recharge.

### Alerts

- The sounds of alerts that come close wait for each other, and the speech of an alert that opens a window is given after the window, so that the window does not cancel it. With the logging level Debug, each alert adds a line to the NVDA log.

### Speed

- The report is faster. The check in the background (every few minutes) makes the list of the devices of Windows, which takes most of the time of a scan, and the report uses it again: the battery levels and the connection status are always read again. A Classic device that is paired or removed is noticed at once, but a Bluetooth LE device that was just paired can be missing from the report until the next check.
- The report reads the volume again only when it says the volume. The names of the audio outputs are kept for ten minutes.
- The checks of the connections (every few seconds) no longer read the volumes or the list of devices again.
- The interval of the background check of the battery levels can be set in the settings, from 1 to 10 minutes (5 by default).
@@@ END

@@@ PATCH 2/16 | buildVars.py | Shorter add-on description (under 2000 characters)
@@@ OLD
		"BT-Batterytics reports the battery level of your Bluetooth devices, remembers how long "
		"each device lasts between two recharges, and shows statistics about it. It is a modified "
		"version of BlueToothBatteryReport by haitun001 and cary-rowen.\n"
		"\n"
		"Battery report\n"
		"Press NVDA+Alt+B (NVDA+Shift+B on a computer that has no battery, such as a desktop PC) "
		"to hear the battery level of every Bluetooth device that Windows can read it from. "
		"Press twice to copy the report to the clipboard, three times to open the settings. "
		"Devices are announced in this order: connected, unknown, disconnected. You choose which "
		"of these groups are announced, and whether the connection type (Classic or LE) and the "
		"connection time are included. Only devices that report their battery level to Windows "
		"can be listed.\n"
		"\n"
		"Connection time and statistics\n"
		"The add-on measures how long each device is connected between two recharges, so you can "
		"see how long it really lasts on one charge. For a device that is often not connected, such "
		"as a keyboard that also uses a dongle, it can count the elapsed time instead. The statistics "
		"window shows, for every device "
		"and every recharge cycle, the connected time, the battery used, the drain rate, the "
		"estimated runtime on a full charge, the trend over the latest cycles and the estimated "
		"time left now. You can give devices names of your own, write a note for each cycle, sort the "
		"lists and choose their "
		"columns, and export the statistics to the clipboard or to a file as plain text, Markdown, "
		"CSV, tab-separated values, JSON or HTML, or open them as a report in your web browser. "
		"Open the window from the settings, or assign a key to the command Open the Bluetooth "
		"battery statistics in the Input Gestures dialog. For a device whose battery level does not "
		"go down evenly, you can set the level at which you usually recharge it, so that the "
		"estimates stay realistic.\n"
		"\n"
		"Alerts\n"
		"Each device can have its own alerts: low battery, battery level drops, device connects "
		"and device disconnects. For true wireless earbuds, the add-on can also estimate how many "
		"charges are left in the charging case and warn you when to charge it. An alert can be "
		"spoken, played as a double beep, or played as a "
		"sound file, and the sound files can be replaced with your own. A low battery alert also "
		"shows a warning dialog. A background check runs every few minutes, which you can set, and "
		"more often while "
		"a device has a connect or disconnect alert.\n"
		"\n"
		"Everything is set in NVDA settings, in the BT-Batterytics category. The records stay on "
		"your computer, in the NVDA configuration folder.\n"
		"\n"
		"Credits: the ideas and the testing with NVDA are by NVDATH. All the modifications to the "
		"code of the original add-on were written by Claude, an AI assistant made by Anthropic, "
		"following the instructions of NVDATH.",
@@@ NEW
		"BT-Batterytics reports the battery level of your Bluetooth devices, remembers how long each device lasts between two recharges, and shows statistics about it. It is a modified version of BlueToothBatteryReport by haitun001 and cary-rowen.\n"
		"\n"
		"Battery report\n"
		"Press NVDA+Alt+B (NVDA+Shift+B on a computer with no battery, such as a desktop PC) to hear the battery level of every Bluetooth device that Windows can read it from. Press twice to copy the report, three times to open the settings. You choose which devices are reported and whether the connection type, the connection time and the audio volume are included.\n"
		"\n"
		"Statistics\n"
		"The add-on measures how long each device is connected between two recharges. The statistics window shows, for every device and every cycle, the connected time, the battery used, the drain rate, the average volume, the estimated runtime on a full charge, the trend and the estimated time left. You can name devices, write notes for cycles, choose the columns, and export to the clipboard or a file (text, Markdown, CSV, JSON, HTML) with notes that explain the values. Open it from the settings, or assign a key to it in the Input Gestures dialog.\n"
		"\n"
		"Alerts\n"
		"Each device can have its own alerts: low battery, battery level drops, connects and disconnects, and the charging case of true wireless earbuds. They can be spoken, played as a beep, or played as sound files that you can replace.\n"
		"\n"
		"For your own analysis, the battery level and volume of each device can also be recorded in a file of its own. Everything is set in NVDA settings, in the BT-Batterytics category. The data stays on your computer, in the NVDA configuration folder.\n"
		"\n"
		"Credits: the ideas and the testing with NVDA are by NVDATH. All the code modifications were written by Claude, an AI assistant made by Anthropic, following the instructions of NVDATH.",
@@@ END

@@@ PATCH 3/16 | buildVars.py | Version 2.0.0
@@@ OLD
	addon_version="1.1.0",
@@@ NEW
	addon_version="2.0.0",
@@@ END

@@@ PATCH 4/16 | buildVars.py | Changelog of 2.0.0 for the add-on store
@@@ OLD
        """First release as BT-Batterytics, a modified version of BlueToothBatteryReport 0.4 by haitun001 and cary-rowen. It keeps its own single-file code: it does not include the refactoring of version 0.4.

The ideas and the testing with NVDA are by NVDATH. All the modifications to the code were written by Claude, an AI assistant made by Anthropic, following the instructions of NVDATH.

### Reporting

- The report runs in a background thread, so NVDA does not freeze while the devices are scanned.
- Press the hotkey once to read the report, twice to copy it to the clipboard, three times to open the settings.
- The default hotkey is NVDA+Shift+B on a computer without a battery (a desktop PC) and NVDA+Alt+B on a computer with a battery (a laptop or tablet), so that NVDA's own battery command is left alone. The choice is made when NVDA starts. If Windows cannot tell, a battery is assumed.
- A settings panel in NVDA settings. Devices to report can be chosen by status: connected, unknown, disconnected.
- Optional connection type (Classic or LE) after the device name.
- Optional connection duration, as reported by Windows (Bluetooth Classic devices only).
- Optional total connection time since the last recharge, remembered across disconnections and NVDA restarts, which also works for LE devices.
- Optional estimate of the charges left in the charging case of true wireless earbuds.
- Names that you give to devices are used in the report and in the alerts.
- Fixed: the Bluetooth radio handle could be closed twice while reading the connection states.

### Connection time tracking

- The connected time of each device is counted between two recharges. A recharge is detected when the battery rises at least 15 points above the lowest level of the cycle, so devices that never reach 100% work too.
- Time is not counted while the device is disconnected, while the battery level rises, or over gaps longer than 15 minutes (for example while the computer sleeps).
- For Bluetooth Classic devices the total is never smaller than the connection time reported by Windows.
- Finished cycles are saved in `btBatterytics_usage.json` in the NVDA configuration folder. Limits can be set for the number of cycles kept per device and for their age.
- Devices are identified by their Bluetooth address: devices with the same name do not share data, and a renamed device keeps its data.
- The measurement of a device can be stopped without losing its data.
- Devices that are not always connected, such as a tri-mode keyboard that also uses a dongle, can count the elapsed time since the last recharge instead of the connected time. It is chosen for each device in the Measuring menu. The time of a cycle runs until the battery level was last seen dropping, a recharge is placed halfway between two readings, and each cycle remembers how its time was counted.
- Durations of two days or more are shown in days.
- A usual recharge level for each device, for devices whose reported battery level does not go down evenly (for example a keyboard that stops working at 55 to 60% and is recharged at about 70%). The estimates of the full charge and of the time left are then calculated down to that level instead of down to 0%.

### Statistics window

- Opened from the settings or by a command of the Input Gestures dialog (no gesture by default).
- A summary list with one row per device and a cycle list. Both are virtual lists, so they stay fast with many cycles.
- Summary columns: status, measuring, alerts, cycles, average, shortest, longest, full charge estimate, drain rate, recharge interval, last recharge, trend, time left estimate. Cycle columns: cycle, state, duration, battery, drain rate, full charge estimate, end.
- In the cycle list only the cycle in progress of each device is shown. Space, double-click or the context menu expands or collapses its finished cycles.
- Devices are listed in the order of the spoken report. F5 scans again and updates the window.
- The columns of both lists can be shown, hidden and moved (Control+Shift+Up and Control+Shift+Down in the Choose columns dialog). The order is used to show, copy and export them.
- Manual sort of the devices and of the finished cycles: Control+Shift+Up and Control+Shift+Down move a device, or a finished cycle of an expanded device. A new device is put first.
- Control+Shift+Left and Control+Shift+Right move the two lists, and the window opens on the first one.
- Context menu and keys (in the menu, the commands without a key come first): select (several rows, Control+Space, Control+A), copy a row or a device (Control+C, Control+Shift+C), delete a row or a device after a question (Control+Delete, Control+Shift+Delete), rename a device (F2), measure or not, choose the columns, sort the devices and the cycles (the choices are remembered), alerts of the device.
- Export (Control+E) of the selected rows, the current device or all rows, copied to the clipboard or saved to a file, as plain text, Markdown, CSV, tab-separated values, JSON or HTML, or opened as an HTML report in the browser. Detailed values (exact seconds, percentages, ISO dates, device identity) are included by default. Only the standard library of Python is used.

### Alerts

- Low battery alert. The setting is the default for all devices, with a default level. Each device can follow it, have a level of its own (it alerts even if the default is off), or never alert. The choice is made in a dialog of the Alerts menu of the device.
- Level drop alert for each device: alerts each time the battery has dropped by a number of points (10 by default).
- Connect and disconnect alerts for each device. The devices are checked every few seconds while one of these alerts is on.
- The alert methods are chosen once for all alerts and can be combined: speech (on by default), a double beep, and the sound of the alert, a .wav file of the `sounds` folder of the add-on (`lowBattery.wav`, `levelDrop.wav`, `deviceConnected.wav`, `deviceDisconnected.wav`, `chargingCase.wav`). A beep replaces a missing file.
- The low battery alert also shows a warning dialog.
- A level drop alert is not given together with a low battery alert of the same device, and the sounds of several alerts play one after another.
- A Browse sound folder button in the settings opens the folder of the sound files, to replace them. The sounds that come with the add-on are from Pixabay, see the readme for the credits.
- Charging case estimate for true wireless earbuds, off by default and set for each device. The add-on counts how many times the case charged the earbuds from the recharges it sees, and alerts when the earbuds are low and the case is nearly empty, so that you charge both together. After the alert, the next time the earbuds are seen recharged, a question asks whether you charged the case, and Yes counts from zero again (Mark case charged, Control+Shift+R, does the same at any time). The typical size of the case is learned from your rounds. It is an estimate, and works best if the earbuds are used mainly with this computer.

### Changed

- Renamed to BT-Batterytics (add-on ID `btBatterytics`). The data and the settings saved under the former name are taken over the first time the add-on runs.
- The alert sound mode (beep or sound file) of earlier versions is replaced by the alert methods.
- The "Only report connected devices" option of version 0.4 is replaced by one option for each status.""",
@@@ NEW
        """This version brings together everything since 1.0.0: a data folder, optional detailed readings, the audio volume of the devices, notes at the end of the exports, a faster report, and many improvements of the statistics window.

### Data and detailed readings

- All the data is now in a folder of its own, `btBatterytics`, in the NVDA configuration folder. The records file of version 1.0.0 is moved into it (as `usage.json`) the first time the add-on runs. The file saved under the former name of the add-on is still copied, and left as it is.
- Optional detailed readings (off by default): the battery level of each device is written to a file of its own, in JSON Lines, in the `readings` folder. The file is named after the device as you see it (the name you gave it, else the name Windows gave), and follows the device when it is renamed. A line is written when the level or the connection status changes, when a recharge is detected, or after half an hour with no change, so the files stay small. Readings older than a number of days are deleted (90 by default, 0 keeps them all). Deleting a device in the statistics deletes its file too.
- The settings have a check box for the readings, the number of days, the space the readings use, and a button that opens the data folder.

### Audio volume

- The volume of the audio output of each device (headphones, speakers) and whether it is muted are read in the background and matched to the device by its name. Nothing has to be installed: NVDA brings what is needed.
- A new option, Show the audio volume of devices, says the volume in the report (off by default).
- The average volume of each cycle is kept, and shown in the new Volume (avg) column of both statistics lists. The lowest and the highest volume of each cycle are kept for the exports with detailed values. The detailed readings hold the volume and the mute state too.

### Statistics and exports

- Exports end with notes that explain how the values were measured and what they cannot tell, so that the people and the AI tools that analyse them know the conditions. They can be turned off in the Export menu (Include notes about the values).
- Export: Control+E exports the current device and Control+Shift+E all the rows of the list. The Export menu opens with the choice of the key checked, and the current device is the default in the context menu.
- A recharge is now detected when the battery rises at least 22 points above the lowest level of the cycle (it was 15), so that a level that jumps up by 20 points for a while and comes back does not split a cycle in two.
- A finished cycle can be moved with Control+Shift+Up and Control+Shift+Down whatever the sort of the cycles. The sort becomes Manual by itself and keeps the order that was shown, for every device. Choosing Manual in the Sort menu also keeps the order in use for the cycles. Devices still need the manual sort of the devices.
- Notes for cycles: Cycle note... in the context menu of the cycle list, or Control+Shift+N, writes a note for a finished cycle or for the cycle in progress. The notes are shown in a new Note column, which is added the first time a note is written, and they are copied and exported with the other columns.
- The estimates are steadier: the cycle in progress is estimated only after the battery went down by 20 points (10 for the finished cycles), and the full charge estimate and the trend count each cycle in proportion to the battery points it used.
- A dip of the reported level that comes back at once (for example 70%, 60%, 70%) no longer counts as the lowest level of the cycle: a lower level counts when it is read twice in a row, or just before a recharge.

### Alerts

- The sounds of alerts that come close wait for each other, and the speech of an alert that opens a window is given after the window, so that the window does not cancel it. With the logging level Debug, each alert adds a line to the NVDA log.

### Speed

- The report is faster. The check in the background (every few minutes) makes the list of the devices of Windows, which takes most of the time of a scan, and the report uses it again: the battery levels and the connection status are always read again. A Classic device that is paired or removed is noticed at once, but a Bluetooth LE device that was just paired can be missing from the report until the next check.
- The report reads the volume again only when it says the volume. The names of the audio outputs are kept for ten minutes.
- The checks of the connections (every few seconds) no longer read the volumes or the list of devices again.
- The interval of the background check of the battery levels can be set in the settings, from 1 to 10 minutes (5 by default).""",
@@@ END

@@@ PATCH 5/16 | readme.md | Spoken format: the volume
@@@ OLD
- `device name battery xx% (connected 2 hr 5 min)`
@@@ NEW
- `device name battery xx% (connected 2 hr 5 min)`

The volume of the audio output can also be said, right after the battery level (see Settings and Audio Volume):

- `device name battery xx%, volume 40%`
- `device name battery xx%, volume muted`
@@@ END

@@@ PATCH 6/16 | readme.md | Settings: show the audio volume
@@@ OLD
- **Show connection type (Classic / LE)** — Append a label indicating whether the device uses Bluetooth Classic or Bluetooth Low Energy.
@@@ NEW
- **Show the audio volume of devices** — Say the volume of the audio output of each device that has one, such as headphones or a speaker, and whether it is muted (off by default, see Audio Volume).
- **Show connection type (Classic / LE)** — Append a label indicating whether the device uses Bluetooth Classic or Bluetooth Low Energy.
@@@ END

@@@ PATCH 7/16 | readme.md | Settings: detailed readings
@@@ OLD
- **Delete finished cycles older than this many days** — 0 keeps them all (the default).
@@@ NEW
- **Delete finished cycles older than this many days** — 0 keeps them all (the default).
- **Record detailed battery readings (a file for each device)** — Write the battery level, the connection status and the volume of each device to a file of its own, for analysis (off by default, see Detailed Readings).
- **Delete detailed readings older than this many days** — 90 by default, 0 keeps them all.
- A line tells how much space the detailed readings use.
- **Open the data folder...** — Opens the folder with the records and the detailed readings (see Data and Settings).
@@@ END

@@@ PATCH 8/16 | readme.md | Audio volume and detailed readings sections
@@@ OLD
## Battery Statistics
@@@ NEW
## Audio Volume

For devices that play sound, such as headphones and speakers, BT-Batterytics also reads the volume of their audio output, because it changes how long the battery lasts. It is read in the background, with the battery levels. Saying it in the report is optional (**Show the audio volume of devices** in the settings).

- Windows has an audio output for each audio device, with a name like "Headphones (Rose Stereo)". The volume is matched to a Bluetooth device when the name of the device is part of the name of the output. If two devices have the same name, or the name of the output does not contain the name of the device, there is no volume for the device.
- It is the volume of Windows for that output, from 0 to 100%, and whether it is muted. It is not a sound level at the ear. If a device has two outputs, for example one for music and one for calls, the one that Windows plays on is used.
- Devices with no audio output that is active (a keyboard, a mouse, headphones that are not connected) have no volume.
- The volume is read when the battery levels are checked, so a short change between two checks is not seen.
- For each cycle the average volume is kept, over the time that is counted. Time while the device is muted counts as 0. The lowest and the highest volume of the cycle (not counting the muted time) are kept as well, and are in the exports with detailed values.
- The average is empty when the volume is known for less than half of the time counted in the cycle, for example for a cycle that began before the volume was recorded, and for devices that count elapsed time.
- The volume can be compared between cycles of the same device. It cannot be compared with the volume used in the tests of a manufacturer, or between different devices. Other things that change battery life, such as noise cancelling, are not recorded: write them in a cycle note.

## Detailed Readings

The statistics keep a summary of each cycle. For anyone who wants to analyse the battery of a device in depth, for example in a spreadsheet or with an AI tool, BT-Batterytics can also record the readings themselves. It is off by default: turn on **Record detailed battery readings** in the settings.

- A file for each device, in the `readings` folder of the data folder (see Data and Settings). It is named after the device as you see it, for example `Rose.jsonl`: the name you gave it, else the name Windows gave. Two devices with the same name get `Rose.jsonl` and `Rose (2).jsonl`. When you rename a device, the file is renamed with it. Which file belongs to which device is kept in the records, so the name is only a label.
- Each line is one reading in JSON Lines format, for example `{"t":1767225600,"l":80,"s":0,"v":45}`:
  - `t` — The time, in seconds since 1970 (UTC).
  - `l` — The battery level, as Windows reports it, before any filtering.
  - `s` — The connection status: 0 connected, 1 unknown, 2 disconnected.
  - `e` — Only when a recharge was detected: `"recharge"`. It marks the scan that detected it, not the moment of the recharge.
  - `v` — The volume of the audio output in percent, only for a device that has one that is active.
  - `m` — 1 when that output is muted.
- A line is written only when it is new information: the level, the status, the volume or the mute changed since the previous line, a recharge was detected, or half an hour passed with no change. A long stretch without lines means that nothing changed.
- A device whose measurement is turned off is not recorded, and neither is a disconnected device that the add-on has never seen connected.
- The level of a device that is not connected is the last one that Windows kept, so read the level together with the status.
- Readings older than **Delete detailed readings older than this many days** (90 by default, 0 keeps them all) are deleted once a day while the add-on records, and when you save the settings. A damaged line is deleted with them. **Delete device** in the statistics deletes the file of the device too.
- The files stay on your computer. They can show when you used your devices.

## Battery Statistics
@@@ END

@@@ PATCH 9/16 | readme.md | Summary list: volume
@@@ OLD
- **Drain rate** — Battery points used per hour of connection, usually, or per day if the device drains slowly.
@@@ NEW
- **Drain rate** — Battery points used per hour of connection, usually, or per day if the device drains slowly.
- **Volume (avg)** — The average volume of the finished cycles, each counting as long as its time (see Audio Volume). It is empty until a finished cycle has a volume. If you chose your columns before, add it in Choose columns.
@@@ END

@@@ PATCH 10/16 | readme.md | Cycle list: volume
@@@ OLD
- **Full charge (est.)** — Estimated runtime on a full charge for that cycle.
@@@ NEW
- **Full charge (est.)** — Estimated runtime on a full charge for that cycle.
- **Volume (avg)** — The average volume during the cycle (see Audio Volume). If you chose your columns before, add it in Choose columns.
@@@ END

@@@ PATCH 11/16 | readme.md | Export: detailed values with volume
@@@ OLD
exact values: seconds, battery percentages, battery points used, ISO 8601 dates.
@@@ NEW
exact values: seconds, battery percentages, battery points used, the average, lowest and highest volume, ISO 8601 dates.
@@@ END

@@@ PATCH 12/16 | readme.md | Export: notes
@@@ OLD
- **Copy to clipboard as** and **Save to a file as** — Plain text,
@@@ NEW
- **Include notes about the values** — Checked by default and remembered. It ends the export with notes that explain how the values were measured and what they cannot tell: the battery levels are the ones Windows reports, how times are counted, that the estimates are extrapolated, what the volume is and is not, and that other conditions are not recorded unless you wrote them in a cycle note. They are for the people and the AI tools that analyse the export, so that you do not have to explain it each time. In JSON they are the `notes` list. In CSV and tab-separated values they are rows after a blank row: uncheck this item if you do not want them in a spreadsheet.
- **Copy to clipboard as** and **Save to a file as** — Plain text,
@@@ END

@@@ PATCH 13/16 | readme.md | Background monitor: recording
@@@ OLD
When the low battery alert, the connection time tracking or an alert of a device is enabled,
@@@ NEW
When the low battery alert, the connection time tracking, the recording of detailed readings or an alert of a device is enabled,
@@@ END

@@@ PATCH 14/16 | readme.md | Background monitor: speed of the report
@@@ OLD
and the rest is still done at the slower pace.
@@@ NEW
and the rest is still done at the slower pace.

The check every few minutes also makes the list of the devices of Windows, which takes most of the time of a scan, and reads the volumes. The report (the hotkey) uses that list again and only reads the battery levels and the connection status again, so it answers quickly. A Classic device that is paired or removed is noticed at once, but a Bluetooth LE device that was just paired can be missing from the report until the next check. The report reads the volume again only when it says the volume (**Show the audio volume of devices**); otherwise it uses the volume that the last check read.
@@@ END

@@@ PATCH 15/16 | readme.md | Data and settings: the data folder
@@@ OLD
The records are stored in `btBatterytics_usage.json` in the NVDA user configuration folder. To back them up, copy this file. Delete the file (while NVDA is not running) to start over.
@@@ NEW
All the data is in the folder `btBatterytics` in the NVDA user configuration folder:

- `usage.json` — The records: the cycles of each device and their notes, and what you chose for each device (name, alerts, how the time is counted, charging case, order).
- `readings` — The detailed readings, a file for each device (see Detailed Readings). It is only there if you turned them on.

To back the data up, copy the folder. To start over, delete the whole folder while NVDA is not running, not only `usage.json`, because the readings files belong to the devices of the records. **Open the data folder** in the settings opens it.
@@@ END

@@@ PATCH 16/16 | readme.md | Data and settings: moving the file of version 1.0
@@@ OLD
The first time BT-Batterytics runs, it takes over what was saved under the former name:
@@@ NEW
The first time version 2.0 runs, the records file of version 1.0 (`btBatterytics_usage.json`, in the NVDA configuration folder) is moved into the data folder, as `usage.json`. The first time BT-Batterytics runs, it takes over what was saved under the former name:
@@@ END
