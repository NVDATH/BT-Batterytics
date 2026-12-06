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

## 1.0.0

First release as BT-Batterytics, a modified version of BlueToothBatteryReport 0.4 by haitun001 and cary-rowen. It keeps its own single-file code: it does not include the refactoring of version 0.4.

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
- The "Only report connected devices" option of version 0.4 is replaced by one option for each status.
