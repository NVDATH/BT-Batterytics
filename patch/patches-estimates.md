# BT-Batterytics — steadier estimates

Whole lines are replaced; File names are given without their folder. Within each file, apply in order. The patches apply on top of the interval patch (patches-interval.md) and the mnemonic patch.

The changes to test_stats.py are for the tests. After the patches: `python scripts/sync_changelog.py`.

---

PATCH 1/18 — stats.py

```text
old_str:

_STATS_MIN_DROP = 10

new_str:

_STATS_MIN_DROP = 10
# The cycle in progress has just started: one step of the reported level is too coarse to give a speed, so it
# needs more battery points than a finished cycle.
_STATS_MIN_DROP_NOW = 20
```

---

PATCH 2/18 — stats.py

```text
old_str:

def _full_charge_seconds(secs: float, start: int | None, end: int | None, span: int = 100) -> float | None:

new_str:

def _full_charge_seconds(
	secs: float,
	start: int | None,
	end: int | None,
	span: int = 100,
	min_drop: int = _STATS_MIN_DROP,
) -> float | None:
```

---

PATCH 3/18 — stats.py

```text
old_str:

	if drop < _STATS_MIN_DROP:

new_str:

	if drop < min_drop:
```

---

PATCH 4/18 — stats.py

```text
old_str:

def _format_full_charge(secs: float, start: int | None, end: int | None, span: int = 100) -> str:
	life = _full_charge_seconds(secs, start, end, span)

new_str:

def _format_full_charge(
	secs: float,
	start: int | None,
	end: int | None,
	span: int = 100,
	min_drop: int = _STATS_MIN_DROP,
) -> str:
	life = _full_charge_seconds(secs, start, end, span, min_drop)
```

---

PATCH 5/18 — stats.py

```text
old_str:

def _describe_trend(lives: list[float]) -> str:
	"""Compare the latest cycles with the earlier ones (full-charge runtimes, oldest first)."""

new_str:

def _weighted_mean(values: list[float], weights: list[float]) -> float:
	"""The mean of the values, each one counting as much as its weight."""
	return sum(value * weight for value, weight in zip(values, weights)) / sum(weights)


def _describe_trend(lives: list[float], weights: list[float] | None = None) -> str:
	"""Compare the latest cycles with the earlier ones (full-charge runtimes, oldest first).

	Each cycle counts as much as its weight, for example the battery points it used: a short cycle is less reliable.
	"""
```

---

PATCH 6/18 — stats.py

```text
old_str:

	recent = lives[-_STATS_TREND_RECENT:]
	earlier = lives[:-_STATS_TREND_RECENT]
	change = (sum(recent) / len(recent)) / (sum(earlier) / len(earlier)) - 1

new_str:

	weights = weights or [1.0] * len(lives)
	recent = _weighted_mean(lives[-_STATS_TREND_RECENT:], weights[-_STATS_TREND_RECENT:])
	earlier = _weighted_mean(lives[:-_STATS_TREND_RECENT], weights[:-_STATS_TREND_RECENT])
	change = recent / earlier - 1
```

---

PATCH 7/18 — stats.py

```text
old_str:

def _cycle_drain_rate(secs: float, start: int | None, end: int | None) -> float | None:
	"""Battery points used per hour during a cycle, or None if too little battery was used to tell."""
	if _full_charge_seconds(secs, start, end) is None:

new_str:

def _cycle_drain_rate(
	secs: float,
	start: int | None,
	end: int | None,
	min_drop: int = _STATS_MIN_DROP,
) -> float | None:
	"""Battery points used per hour during a cycle, or None if too little battery was used to tell."""
	if _full_charge_seconds(secs, start, end, 100, min_drop) is None:
```

---

PATCH 8/18 — stats.py

```text
old_str:

	if not records and _full_charge_seconds(current["secs"], current["from"], current["to"]) is not None:

new_str:

	current_life = _full_charge_seconds(
		current["secs"],
		current["from"],
		current["to"],
		100,
		_STATS_MIN_DROP_NOW,
	)
	if not records and current_life is not None:
```

---

PATCH 9/18 — stats.py

```text
old_str:

	runtimes = [
		runtime
		for runtime in (_full_charge_seconds(r["secs"], r["from"], r["to"]) for r in history)
		if runtime is not None
	]
	return sum(runtimes) / len(runtimes) if runtimes else None

new_str:

	pairs = [
		(runtime, r["from"] - r["to"])
		for r in history
		if (runtime := _full_charge_seconds(r["secs"], r["from"], r["to"])) is not None
	]
	runtimes = [runtime for runtime, used in pairs]
	weights = [used for runtime, used in pairs]
	return _weighted_mean(runtimes, weights) if pairs else None
```

---

PATCH 10/18 — stats.py

```text
old_str:

				_format_drain_rate(_cycle_drain_rate(current["secs"], current["from"], current["to"])),
				_format_full_charge(current["secs"], current["from"], current["to"], span),

new_str:

				_format_drain_rate(
					_cycle_drain_rate(current["secs"], current["from"], current["to"], _STATS_MIN_DROP_NOW),
				),
				_format_full_charge(
					current["secs"],
					current["from"],
					current["to"],
					span,
					_STATS_MIN_DROP_NOW,
				),
```

---

PATCH 11/18 — stats.py

```text
old_str:

				_whole(_full_charge_seconds(current["secs"], current["from"], current["to"], span)),
				None,
				_rounded(_cycle_drain_rate(current["secs"], current["from"], current["to"])),

new_str:

				_whole(
					_full_charge_seconds(
						current["secs"],
						current["from"],
						current["to"],
						span,
						_STATS_MIN_DROP_NOW,
					),
				),
				None,
				_rounded(
					_cycle_drain_rate(current["secs"], current["from"], current["to"], _STATS_MIN_DROP_NOW),
				),
```

---

PATCH 12/18 — stats.py

```text
old_str:

		runtimes = [
			runtime
			for runtime in (_full_charge_seconds(r["secs"], r["from"], r["to"], span) for r in history)
			if runtime is not None
		]

new_str:

		usable = [
			(runtime, r["from"] - r["to"])
			for r in history
			if (runtime := _full_charge_seconds(r["secs"], r["from"], r["to"], span)) is not None
		]
		runtimes = [runtime for runtime, used in usable]
		weights = [used for runtime, used in usable]
```

---

PATCH 13/18 — stats.py

```text
old_str:

		full_charge = sum(runtimes) / len(runtimes) if runtimes else None

new_str:

		full_charge = _weighted_mean(runtimes, weights) if runtimes else None
```

---

PATCH 14/18 — stats.py

```text
old_str:

			_describe_trend(runtimes),

new_str:

			_describe_trend(runtimes, weights),
```

---

PATCH 15/18 — stats.py

```text
old_str:

			runtimes = [
				runtime
				for runtime in (_full_charge_seconds(r["secs"], r["from"], r["to"], span) for r in history)
				if runtime is not None
			]
			return sum(runtimes) / len(runtimes) if runtimes else None

new_str:

			usable = [
				(runtime, r["from"] - r["to"])
				for r in history
				if (runtime := _full_charge_seconds(r["secs"], r["from"], r["to"], span)) is not None
			]
			if not usable:
				return None
			return _weighted_mean([runtime for runtime, used in usable], [used for runtime, used in usable])
```

---

PATCH 16/18 — test_stats.py

```text
old_str:

	assert dialog._listsOrder == ["cycles", "summary"] and window.beeps

new_str:

	assert dialog._listsOrder == ["cycles", "summary"] and window.beeps


def _a6_rows(bt, device):
	"""The eight finished cycles of a speaker that is used the same way every time (seconds, from, to)."""
	tracker = bt.usage.UsageTracker()
	tracker.update([device(100)], now=1e6, count=False)
	cycles = [
		(23690, 100, 10),
		(18000, 100, 10),
		(21824, 100, 10),
		(16309, 100, 20),
		(16992, 100, 20),
		(3220, 100, 80),
		(11856, 100, 50),
		(23527, 90, 10),
	]
	tracker._data["AA"]["history"] = [
		{"end": float(n), "secs": float(secs), "from": start, "to": end, "pos": -float(n), "elapsed": False}
		for n, (secs, start, end) in enumerate(cycles, 1)
	]
	return tracker, tracker.get_rows()


def test_the_full_charge_estimate_counts_each_cycle_by_the_battery_points_it_used(bt, device):
	tracker, rows = _a6_rows(bt, device)
	labels = [column[1] for column in bt.stats._summary_columns()]
	summary = dict(zip(labels, bt.stats._build_usage_summary_rows(rows)[0].text))
	# 135418 seconds for 580 points: 6 hours 29 minutes (the mean of the eight estimates would be 6 hours 18)
	assert summary["Full charge (est.)"] == "6 hr 29 min"
	assert bt.stats._average_full_charge_seconds(rows[0][1]) == pytest.approx(135418 * 100 / 580)


def test_the_trend_counts_each_cycle_by_the_battery_points_it_used(bt):
	lives = [10.0, 10.0, 10.0, 10.0, 15.0, 10.0, 10.0]
	# the latest cycle that is 50 percent longer used 10 points only, the two others 90
	weights = [90, 90, 90, 90, 10, 90, 90]
	assert bt.stats._describe_trend(lives) == "17% longer"
	assert bt.stats._describe_trend(lives, weights) == "stable"


def test_the_cycle_in_progress_needs_twenty_battery_points_for_an_estimate(bt, device):
	tracker = bt.usage.UsageTracker()
	tracker.update([device(100)], now=1e6, count=False)
	entry = tracker._data["AA"]

	def current_row(secs, lowest):
		entry.update({"active": float(secs), "min_level": lowest, "level": lowest})
		rows = tracker.get_rows()
		labels = [column[1] for column in bt.stats._cycle_columns() if column[0] != "state"]
		cycle = dict(zip(labels, bt.stats._build_usage_cycle_blocks(rows)[0][1].text))
		summary = dict(zip([column[1] for column in bt.stats._summary_columns()], bt.stats._build_usage_summary_rows(rows)[0].text))
		return cycle, summary

	# one step of 10 points in 2 minutes 48 seconds: no speed, no estimate
	cycle, summary = current_row(168, 90)
	assert cycle["Drain rate"] == "" and cycle["Full charge (est.)"] == ""
	assert summary["Left now (est.)"] == "" and summary["Drain rate"] == ""
	# two steps
	cycle, summary = current_row(1000, 80)
	assert cycle["Drain rate"] == "72.0%/hr" and cycle["Full charge (est.)"] == "1 hr 23 min"
	assert summary["Drain rate"] == "72.0%/hr"
	# a finished cycle needs only 10 points
	entry["history"] = [{"end": 1.0, "secs": 3600.0, "from": 100, "to": 90, "pos": 0.0, "elapsed": False}]
	assert bt.stats._build_usage_cycle_blocks(tracker.get_rows())[0][2][0].text[4] == "10.0%/hr"
```

---

PATCH 17/18 — readme.md

```text
old_str:

Estimates ignore cycles that used fewer than 10 battery points, because Bluetooth battery levels are often reported in coarse steps. An empty cell means there is not enough data yet. Estimates become more reliable as more cycles are recorded.

new_str:

Estimates ignore cycles that used fewer than 10 battery points, because Bluetooth battery levels are often reported in coarse steps. The cycle in progress needs 20 points, because it has only just started and one coarse step would give a very wrong speed. The full charge estimate and the trend count each cycle in proportion to the battery points it used, so that a short cycle weighs less than a long one. An empty cell means there is not enough data yet. Estimates become more reliable as more cycles are recorded.
```

---

PATCH 18/18 — changelog.md

```text
old_str:

- The interval of the background check of the battery levels can be set in the settings, from 1 to 10 minutes (5 by default).

new_str:

- The interval of the background check of the battery levels can be set in the settings, from 1 to 10 minutes (5 by default).
- The estimates are steadier: the cycle in progress is estimated only after the battery went down by 20 points (10 for the finished cycles), and the full charge estimate and the trend count each cycle in proportion to the battery points it used.
```
