# Patch: average volume in the summary list

Files to open before applying: stats.py

@@@ PATCH 1/5 | addon/globalPlugins/btBatterytics/stats.py | Volume column of the summary list
@@@ OLD
		("drain", _("Drain rate"), 100),
		("recharged_every", _("Recharged every"), 130),

@@@ NEW
		("drain", _("Drain rate"), 100),
		# Translators: column header of the summary list: the average volume of the audio output of the device
		("volume", _("Volume (avg)"), 100),
		("recharged_every", _("Recharged every"), 130),

@@@ END

@@@ PATCH 2/5 | addon/globalPlugins/btBatterytics/stats.py | Average volume of the finished cycles
@@@ OLD
		case_used = current["case_used"] if current["case_enabled"] else None
		text = (

@@@ NEW
		case_used = current["case_used"] if current["case_enabled"] else None
		# The volume of each cycle counts as much as the time of the cycle. Cycles without a volume are left out.
		volumes = [(record["vol"], record["secs"]) for record in history if record.get("vol") is not None]
		average_volume = (
			round(sum(volume * secs for volume, secs in volumes) / sum(secs for volume, secs in volumes))
			if volumes and sum(secs for volume, secs in volumes) > 0
			else None
		)
		text = (

@@@ END

@@@ PATCH 3/5 | addon/globalPlugins/btBatterytics/stats.py | Average volume text in the summary row
@@@ OLD
			_format_drain_rate(drain),
			_format_long_duration(interval) if interval is not None else "",

@@@ NEW
			_format_drain_rate(drain),
			_format_volume(average_volume),
			_format_long_duration(interval) if interval is not None else "",

@@@ END

@@@ PATCH 4/5 | addon/globalPlugins/btBatterytics/stats.py | Average volume in the detailed values of the summary row
@@@ OLD
			current["charge_at"] or None,
		)

@@@ NEW
			current["charge_at"] or None,
			average_volume,
		)

@@@ END

@@@ PATCH 5/5 | addon/globalPlugins/btBatterytics/stats.py | Detail header of the average volume of a device
@@@ OLD
		_("Recharge level (%)"),
	)

@@@ NEW
		_("Recharge level (%)"),
		# Translators: extra column header of the exports with detailed values
		_("Average volume (%)"),
	)

@@@ END
