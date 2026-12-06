# Patch: notes at the end of the exports, and the lowest and highest volume of each cycle

Files to open before applying: usage.py, stats.py, statswindow.py, settings.py

@@@ PATCH 1/24 | addon/globalPlugins/btBatterytics/usage.py | Load the lowest and highest volume of the finished cycles
@@@ OLD
										"vol": self._optional_number(record.get("vol"), int),

@@@ NEW
										"vol": self._optional_number(record.get("vol"), int),
										"vol_min": self._optional_number(record.get("vol_min"), int),
										"vol_max": self._optional_number(record.get("vol_max"), int),

@@@ END

@@@ PATCH 2/24 | addon/globalPlugins/btBatterytics/usage.py | Load the lowest and highest volume of the cycle in progress
@@@ OLD
							"vol_secs": float(entry.get("vol_secs") or 0.0),

@@@ NEW
							"vol_secs": float(entry.get("vol_secs") or 0.0),
							"vol_min": self._optional_number(entry.get("vol_min"), int),
							"vol_max": self._optional_number(entry.get("vol_max"), int),

@@@ END

@@@ PATCH 3/24 | addon/globalPlugins/btBatterytics/usage.py | Volume of a cycle: when it is known, average, lowest and highest
@@@ OLD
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

@@@ NEW
	@staticmethod
	def _volume_known(entry: dict) -> bool:
		"""Whether the volume is known for at least half of the time that is counted in the cycle in progress.

		If not (for example the cycle began before the volume was recorded, or the device has no audio output),
		a figure from a short part of the cycle is misleading.
		"""
		seconds = entry.get("vol_secs", 0.0)
		return seconds > 0 and seconds >= entry["active"] / 2

	@classmethod
	def _average_volume(cls, entry: dict) -> int | None:
		"""The average volume (percent) of the cycle in progress, over the time that is counted."""
		if not cls._volume_known(entry):
			return None
		return round(entry.get("vol_sum", 0.0) / entry["vol_secs"])

	@classmethod
	def _volume_range(cls, entry: dict) -> tuple[int | None, int | None]:
		"""The lowest and the highest volume read in the cycle in progress while the device was not muted."""
		if not cls._volume_known(entry):
			return None, None
		return entry.get("vol_min"), entry.get("vol_max")

@@@ END

@@@ PATCH 4/24 | addon/globalPlugins/btBatterytics/usage.py | Lowest and highest volume go into the finished cycle
@@@ OLD
								"to": entry["min_level"],
								"vol": self._average_volume(entry),

@@@ NEW
								"to": entry["min_level"],
								"vol": self._average_volume(entry),
								"vol_min": self._volume_range(entry)[0],
								"vol_max": self._volume_range(entry)[1],

@@@ END

@@@ PATCH 5/24 | addon/globalPlugins/btBatterytics/usage.py | A new cycle starts without volume range
@@@ OLD
					entry["vol_sum"] = entry["vol_secs"] = 0.0
					entry["cycle_start"] = recharged_at

@@@ NEW
					entry["vol_sum"] = entry["vol_secs"] = 0.0
					entry["vol_min"] = entry["vol_max"] = None
					entry["cycle_start"] = recharged_at

@@@ END

@@@ PATCH 6/24 | addon/globalPlugins/btBatterytics/usage.py | Count the lowest and highest volume
@@@ OLD
							entry["vol_secs"] = entry.get("vol_secs", 0.0) + delta

@@@ NEW
							entry["vol_secs"] = entry.get("vol_secs", 0.0) + delta
							if not device.muted:
								# The lowest and the highest volume while it was audible (muted time is left out).
								low, high = entry.get("vol_min"), entry.get("vol_max")
								entry["vol_min"] = device.volume if low is None else min(low, device.volume)
								entry["vol_max"] = device.volume if high is None else max(high, device.volume)

@@@ END

@@@ PATCH 7/24 | addon/globalPlugins/btBatterytics/usage.py | The statistics get the volume range of the cycle in progress
@@@ OLD
						"note": entry["note"],
						"vol": self._average_volume(entry),

@@@ NEW
						"note": entry["note"],
						"vol": self._average_volume(entry),
						"vol_min": self._volume_range(entry)[0],
						"vol_max": self._volume_range(entry)[1],

@@@ END

@@@ PATCH 8/24 | addon/globalPlugins/btBatterytics/usage.py | Restarting the cycle restarts its volume range
@@@ OLD
			entry["vol_sum"] = entry["vol_secs"] = 0.0
			entry["cycle_start"] = time.time()

@@@ NEW
			entry["vol_sum"] = entry["vol_secs"] = 0.0
			entry["vol_min"] = entry["vol_max"] = None
			entry["cycle_start"] = time.time()

@@@ END

@@@ PATCH 9/24 | addon/globalPlugins/btBatterytics/usage.py | Changing the way the time is counted restarts the volume range
@@@ OLD
			entry["vol_sum"] = entry["vol_secs"] = 0.0
			if entry["level"] is not None:

@@@ NEW
			entry["vol_sum"] = entry["vol_secs"] = 0.0
			entry["vol_min"] = entry["vol_max"] = None
			if entry["level"] is not None:

@@@ END

@@@ PATCH 10/24 | addon/globalPlugins/btBatterytics/stats.py | Import the numbers used in the notes
@@@ OLD
from .usage import _CASE_COLUMNS, _case_capacity, _case_left

@@@ NEW
from .usage import (
	_CASE_COLUMNS,
	_USAGE_MAX_GAP_SECONDS,
	_USAGE_MIN_CYCLE_SECONDS,
	_USAGE_RECHARGE_RISE,
	_case_capacity,
	_case_left,
)

@@@ END

@@@ PATCH 11/24 | addon/globalPlugins/btBatterytics/stats.py | Detail headers of the volume range
@@@ OLD
		_("Drain rate (points/hour)"),
		# Translators: extra column header of the exports with detailed values
		_("Average volume (%)"),

@@@ NEW
		_("Drain rate (points/hour)"),
		# Translators: extra column headers of the exports with detailed values
		_("Average volume (%)"),
		_("Lowest volume (%)"),
		_("Highest volume (%)"),

@@@ END

@@@ PATCH 12/24 | addon/globalPlugins/btBatterytics/stats.py | Volume range of the cycle in progress
@@@ OLD
				current["vol"],
			),
		)
		finished_rows = []

@@@ NEW
				current["vol"],
				current["vol_min"],
				current["vol_max"],
			),
		)
		finished_rows = []

@@@ END

@@@ PATCH 13/24 | addon/globalPlugins/btBatterytics/stats.py | Volume range of a finished cycle
@@@ OLD
						record.get("vol"),
					),
				),
			)
		blocks.append(
@@@ NEW
						record.get("vol"),
						record.get("vol_min"),
						record.get("vol_max"),
					),
				),
			)
		blocks.append(
@@@ END

@@@ PATCH 14/24 | addon/globalPlugins/btBatterytics/stats.py | The notes at the end of an export
@@@ OLD
def _format_export(fmt, title, headers, rows) -> str:
	"""The rows of a statistics list in one of the export formats. Only the standard library is used.

	The values can be numbers or None (an empty cell): JSON keeps the numbers.
	"""
	if fmt == "json":
		data = {
			"title": title,
			"exported": datetime.now().isoformat(timespec="seconds"),
			"rows": [dict(zip(headers, row)) for row in rows],
		}
		return json.dumps(data, ensure_ascii=False, indent=2) + "\n"
	cells = [[_cell_text(value) for value in row] for row in rows]
	if fmt == "csv":
		buffer = io.StringIO()
		writer = csv.writer(buffer, lineterminator="\r\n")
		writer.writerow(headers)
		writer.writerows(cells)
		return buffer.getvalue()
	if fmt == "tsv":

		def clean(cell):
			return cell.replace("\t", " ").replace("\r", " ").replace("\n", " ")

		return "".join("\t".join(clean(cell) for cell in row) + "\r\n" for row in [headers, *cells])

@@@ NEW
def _export_notes(summary: bool, volume: bool, detailed: bool) -> list[str]:
	"""The notes at the end of an export: how the values were measured and what they cannot tell.

	They are for the people and the AI tools that analyse the export, so that nobody has to explain them.
	summary: the export is the summary list (else the cycle list). volume: the export has volume values.
	detailed: the export has the detailed values (these include the lowest and the highest volume).
	"""
	# Translators: notes at the end of an export of the statistics. They explain how the values were measured,
	# for the people and the AI tools that analyse the export. {gap}, {minimum}, {points}, {drop} and {drop_now} are numbers.
	notes = [
		_("Battery levels are the ones Windows reports for the device. Some devices report them in steps of 10% or more."),
		_(
			"Times are connected times, unless the Time counted column says elapsed time. Gaps of more than {gap} "
			"minutes between two checks (for example while the computer sleeps) are not counted, and cycles "
			"shorter than {minimum} minutes are not saved.",
		).format(gap=_USAGE_MAX_GAP_SECONDS // 60, minimum=_USAGE_MIN_CYCLE_SECONDS // 60),
		_(
			"A recharge is detected when the level rises at least {points} points above the lowest level of the "
			"cycle. The lowest level counts when it is read twice in a row, so a dip that comes back at once is "
			"ignored.",
		).format(points=_USAGE_RECHARGE_RISE),
		_(
			"The first cycle of a device may be shorter than the real one, because counting starts when the device "
			"is first seen, at any battery level.",
		),
		_(
			"The estimates (full charge, time left) are extrapolated from the battery points used, not measured "
			"down to an empty battery. A cycle that used fewer than {drop} battery points has no estimate "
			"({drop_now} for the cycle in progress).",
		).format(drop=_STATS_MIN_DROP, drop_now=_STATS_MIN_DROP_NOW),
		_(
			"If a usual recharge level is set for a device, its estimates are calculated down to that level "
			"instead of down to 0%.",
		),
	]
	if summary:
		notes.append(
			_(
				"The columns of the summary (average, shortest, longest, full charge, trend) use only the finished "
				"cycles whose time was counted the way the device is counted now.",
			),
		)
	else:
		notes.append(_("The Note column holds what the user wrote about the cycle, for example the conditions of use."))
	if volume:
		notes += [
			_(
				"Volume is the volume that Windows reports for the audio output of the device, from 0 to 100%, "
				"averaged over the time counted in the cycle. Time while the device was muted counts as 0. "
				"It is empty when the volume is known for less than half of that time, when the device has no "
				"audio output, and for devices that count elapsed time.",
			),
			_(
				"The volume is read at each check, every few minutes, so short changes can be missed. An average can "
				"also hide changes, for example 20% for half of the cycle and 80% for the other half.",
			),
			_(
				"It is the volume of Windows, not a sound level at the ear. It can be compared between cycles of the "
				"same device, but not between devices, and not with the volume used in the tests of a manufacturer.",
			),
			_(
				"Other conditions that change battery life (noise cancelling, audio codec, equalizer, use with other "
				"devices, temperature, age of the battery) are not recorded, except in the notes the user wrote.",
			),
		]
		if detailed:
			notes.append(
				_(
					"The lowest and the highest volume are the extremes read while time was counted and the device "
					"was not muted.",
				),
			)
	return notes


def _format_export(fmt, title, headers, rows, notes=None) -> str:
	"""The rows of a statistics list in one of the export formats. Only the standard library is used.

	The values can be numbers or None (an empty cell): JSON keeps the numbers. The notes, if any, come at the end.
	"""
	notes = notes or []
	# Translators: heading of the notes at the end of an export of the statistics
	notes_heading = _("Notes")
	if fmt == "json":
		data = {
			"title": title,
			"exported": datetime.now().isoformat(timespec="seconds"),
			"rows": [dict(zip(headers, row)) for row in rows],
		}
		if notes:
			data["notes"] = list(notes)
		return json.dumps(data, ensure_ascii=False, indent=2) + "\n"
	cells = [[_cell_text(value) for value in row] for row in rows]
	if fmt == "csv":
		buffer = io.StringIO()
		writer = csv.writer(buffer, lineterminator="\r\n")
		writer.writerow(headers)
		writer.writerows(cells)
		if notes:
			writer.writerow([])
			writer.writerow([notes_heading])
			writer.writerows([[note] for note in notes])
		return buffer.getvalue()
	if fmt == "tsv":

		def clean(cell):
			return cell.replace("\t", " ").replace("\r", " ").replace("\n", " ")

		lines = [headers, *cells]
		if notes:
			lines += [[], [notes_heading], *[[note] for note in notes]]
		return "".join("\t".join(clean(cell) for cell in row) + "\r\n" for row in lines)

@@@ END

@@@ PATCH 15/24 | addon/globalPlugins/btBatterytics/stats.py | Notes at the end of the Markdown export
@@@ OLD
		lines += ["| " + " | ".join(cell_text(cell) for cell in row) + " |" for row in cells]
		return "\n".join(lines) + "\n"

@@@ NEW
		lines += ["| " + " | ".join(cell_text(cell) for cell in row) + " |" for row in cells]
		if notes:
			lines += ["", f"## {notes_heading}", "", *[f"- {note}" for note in notes]]
		return "\n".join(lines) + "\n"

@@@ END

@@@ PATCH 16/24 | addon/globalPlugins/btBatterytics/stats.py | Notes at the end of the HTML export
@@@ OLD
			f'<table border="1">\n<thead><tr>{head}</tr></thead>\n<tbody>\n{body}</tbody>\n</table>\n'
			"</body></html>\n"
		)

@@@ NEW
			f'<table border="1">\n<thead><tr>{head}</tr></thead>\n<tbody>\n{body}</tbody>\n</table>\n'
			+ (
				f"<h2>{escape(notes_heading)}</h2>\n<ul>\n"
				+ "".join(f"<li>{escape(note)}</li>\n" for note in notes)
				+ "</ul>\n"
				if notes
				else ""
			)
			+ "</body></html>\n"
		)

@@@ END

@@@ PATCH 17/24 | addon/globalPlugins/btBatterytics/stats.py | Notes at the end of the plain text export
@@@ OLD
	return "\n".join([title, *(_format_row_text(headers, row) for row in cells)]) + "\n"

@@@ NEW
	lines = [title, *(_format_row_text(headers, row) for row in cells)]
	if notes:
		lines += ["", f"{notes_heading}:", *[f"- {note}" for note in notes]]
	return "\n".join(lines) + "\n"

@@@ END

@@@ PATCH 18/24 | addon/globalPlugins/btBatterytics/statswindow.py | Import the notes of the exports
@@@ OLD
	_export_formats,
	_flatten_cycle_blocks,

@@@ NEW
	_export_formats,
	_export_notes,
	_flatten_cycle_blocks,

@@@ END

@@@ PATCH 19/24 | addon/globalPlugins/btBatterytics/statswindow.py | Remember whether the exports have notes
@@@ OLD
		self._exportDetailed = section["statsExportDetailed"]

@@@ NEW
		self._exportDetailed = section["statsExportDetailed"]
		self._exportNotes = section["statsExportNotes"]

@@@ END

@@@ PATCH 20/24 | addon/globalPlugins/btBatterytics/statswindow.py | Export menu: check box for the notes
@@@ OLD
		self.Bind(wx.EVT_MENU, lambda e: self._setExportDetailed(not self._exportDetailed), detailedItem)
		menu.AppendSeparator()

@@@ NEW
		self.Bind(wx.EVT_MENU, lambda e: self._setExportDetailed(not self._exportDetailed), detailedItem)
		# Translators: a check box item of the Export menu. When checked, exports end with notes that explain how
		# the values were measured and what they cannot tell.
		notesItem = menu.AppendCheckItem(wx.ID_ANY, _("Include &notes about the values"))
		notesItem.Check(self._exportNotes)
		self.Bind(wx.EVT_MENU, lambda e: self._setExportNotes(not self._exportNotes), notesItem)
		menu.AppendSeparator()

@@@ END

@@@ PATCH 21/24 | addon/globalPlugins/btBatterytics/statswindow.py | Setting and notes of the exports
@@@ OLD
	def _setExportDetailed(self, detailed):
		self._exportDetailed = detailed
		config.conf["btBatterytics"]["statsExportDetailed"] = detailed

@@@ NEW
	def _setExportDetailed(self, detailed):
		self._exportDetailed = detailed
		config.conf["btBatterytics"]["statsExportDetailed"] = detailed

	def _setExportNotes(self, notes):
		self._exportNotes = notes
		config.conf["btBatterytics"]["statsExportNotes"] = notes

	def _exportNotesFor(self, statsList):
		"""The notes for the end of an export of a list: none if the user turned them off."""
		if not self._exportNotes:
			return []
		volume = self._exportDetailed or "volume" in statsList.visibleIds()
		return _export_notes(statsList is self.summaryList, volume, self._exportDetailed)

@@@ END

@@@ PATCH 22/24 | addon/globalPlugins/btBatterytics/statswindow.py | Notes in the exports to the clipboard and to files
@@@ OLD
		text = _format_export(fmt, title, headers, rows)

@@@ NEW
		text = _format_export(fmt, title, headers, rows, self._exportNotesFor(statsList))

@@@ END

@@@ PATCH 23/24 | addon/globalPlugins/btBatterytics/statswindow.py | Notes in the HTML report
@@@ OLD
		if not self._writeFile(path, "html", _format_export("html", title, headers, rows)):

@@@ NEW
		if not self._writeFile(
			path,
			"html",
			_format_export("html", title, headers, rows, self._exportNotesFor(statsList)),
		):

@@@ END

@@@ PATCH 24/24 | addon/globalPlugins/btBatterytics/settings.py | Configuration: notes in the exports
@@@ OLD
	"statsExportDetailed": "boolean(default=True)",

@@@ NEW
	"statsExportDetailed": "boolean(default=True)",
	"statsExportNotes": "boolean(default=True)",

@@@ END
