# plan-01 — BT-Batterytics 2.0.0 (handoff for the next chat)

## Goal

Release 2.0.0 (the 1.0.0 release is already on the add-on store, so users with 1.0 data exist). Next chat:
translation of readme, add-on strings (.po) and the other languages. Then analysis of the real data.

## Upload again at the start of the next chat

- The add-on source of 2.0 (`btBatterytics-*.md` with all the `.py` files). It is NOT in the project now:
  the only copy I had was an old snapshot (it said `_USAGE_RECHARGE_RISE = 15`; the real code is 22, see below).
- Files changed in this chat (all should be in that upload): `__init__.py`, `bluetooth.py`, `usage.py`, `stats.py`,
  `statswindow.py`, `settings.py`, new `readings.py`, new `audio.py`; tests `test_alerts.py` (patched),
  new `test_readings.py`, `test_volume.py`, `test_export_notes.py`, `test_scan_cache.py`; docs `readme.md`,
  `changelog.md`, `buildVars.py`. The project tests md already holds the final versions of the new tests.
- For the translation: `readme.md` (= readme_en), the other-language readmes, the `.po` files.

## Patches delivered in this chat (in order), with status

1. Data folder `btBatterytics/` (`usage.json` + `readings/`), migration of the 1.0 file, detailed readings (JSONL, one file per device), settings (record, days, size, open folder). New `readings.py`. Applied.
2. Readings files named after the device as the user sees it (alias, else Windows name), renamed with it; mapping kept in `usage.json` (`readings_file`). `readings.py` replaced. Applied.
3. Audio volume: `audio.py` (pycaw), `BluetoothDevice.volume/muted`, report option "Show the audio volume of devices", average volume per cycle (Volume (avg) column), readings fields `v`/`m`. Applied.
4. Volume (avg) column in the summary list. Applied.
5. Notes at the end of every export (Export menu check box "Include notes about the values", conf `statsExportNotes`), lowest/highest volume per cycle (detailed export only). Applied.
6. Speed: filtered listing for the newer pycaw with fallback for the older one, volume cache for scans that do not say the volume. Applied (logs received).
7. Timing lines at the info level (temporary). Applied (logs received).
8. Report speed: list of Windows devices reused (`nodes_max_age`), lighter volume reading (one property per output) with fallback. Applied (logs received).
9. `audio.py`: diagnostic timing, then `gc.collect(1)` instead of a full collection, names of outputs cached 10 min. Applied (logs received).
10. Removal of all temporary timing code, clean `audio.py`. Delivered; user did not confirm it was applied (check that no `perf_counter` is left).
11. Docs 2.0.0: changelog (1.1.0 merged into 2.0.0), readme sections (Audio Volume, Detailed Readings, Data and Settings, Export notes, Background Monitor), `buildVars.py` (version 2.0.0, description 1,840 characters, store changelog). User reports the project docs are updated to 2.0.

## Decisions and what did not work

- Recharge rise is 22 points in the real code (project tests assert it; the docs say it). The old source snapshot (15) was stale. The notes of the exports and `test_export_notes.py` read the constant.
- Volume is matched to a Bluetooth device by name (longest name wins; equal names get nothing). `GetSpeakers()` is NOT used to read it (it is the PC default output). `GetAllDevices()` takes no parameters in the older pycaw (20240210) and (flow, state) in the newer (20260927): code tries the newer call and falls back.
- Measured in NVDA: full `gc.collect()` cost 60–150 ms (most of the volume reading), reading a name 20–70 ms. Fixed: `gc.collect(1)` and a name cache. Volume reading now 4–7 ms warm, 28–36 ms cold.
- Report: before 310–370 ms; after, 190–200 ms with the volume still read, now about 30–50 ms warm (volume 4–7, list 2, battery/status 8–22, records 4–20). First report after NVDA starts is still about 300 ms (cold list and names).
- Trade-off accepted: a Bluetooth LE device just paired may be missing from the report until the next background check (a Classic pairing/removal is detected at once).
- Rejected because of no evidence: using the volume in the estimation formulas (Left now, Full charge). Volume is stored and exported as a condition of each cycle, for comparison with a manufacturer's claim and for analysis outside the add-on.
- Not done: warm-up scan after NVDA starts (idea, would need a line in the changelog); readings in the Export menu; summary split by volume threshold.

## Constraints from now on

- 1.0.0 users exist: every change to `usage.json`, the settings keys or the file layout needs a migration or a tolerant loader (new fields are read with defaults; the 1.0 file is moved by `_take_over_legacy_file`). Never rename a settings key.
- Patches are applied by the user as delivered. After a patch, the baseline is the uploaded source plus all patches.

## Next steps

1. Translation (next chat): readme in each language, `.po` files. Many new strings were added: settings (volume, detailed readings, open data folder, space used), the Export menu item, the Volume (avg) and the lowest/highest volume headers, the report phrases (", volume {volume}%", ", volume muted"), and the long export notes (translate those last: they may be reworded). Placeholders such as `{size}`, `{volume}`, `{gap}`, `{points}` must be kept. Decide then: translate directly or send patches.
2. Analysis of the user's data (after the user sends it): Rose oscillates for real; the user now checks every 1 minute for all devices, and the level-drop / low-battery alerts fire repeatedly. Hypothesis, not verified: the alert re-arms every time the level comes back up. Look at the log and the `.jsonl` of Rose before changing anything; decide whether a rule (for example a hysteresis) helps most devices.
3. Only if the data shows that volume changes the drain: an optional per-device use in "Left now". Otherwise leave the volume as information.
4. Optional: warm-up scan, readings in the Export menu.

## Tests still to run (by hand)

- Upgrade from a real 1.0.0 install (copy of the user's configuration): the 1.0 file is moved into `btBatterytics/usage.json`, settings are kept, new settings take their defaults.
- Export in all six formats: notes at the end; the check box turns them off; Control+E and Control+Shift+E.
- Volume: report with the option on and off; muted; a device without audio; the older pycaw (NVDA with pycaw 20240210) must still give the volume.
- Detailed readings: file names after a rename; deleting a device removes its file; the size line in the settings.
- Rose with 1-minute checks: send the NVDA log lines and the `.jsonl` file.
