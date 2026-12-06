"""Stubs of the NVDA modules, so that the logic of the add-on can be tested without NVDA.

The tests only run the code that does not need a screen or a Bluetooth radio. Anything that touches
wx, gui or ui is replaced by a small fake in the test that needs it.
"""

import ctypes
import re
import sys
import types
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest


class _Meta(type):
	def __getattr__(cls, name):
		if name.startswith("__"):
			raise AttributeError(name)
		return Dummy


class Dummy(metaclass=_Meta):
	"""Stands for any class or object of NVDA: it accepts any attribute and any call."""

	def __init__(self, *args, **kwargs):
		pass

	def __getattr__(self, name):
		if name.startswith("__"):
			raise AttributeError(name)
		return Dummy()

	def __call__(self, *args, **kwargs):
		return Dummy()


class _Config(dict):
	spec: dict = {}
	profiles = [{}]


def _install_stubs():
	if not hasattr(ctypes, "WinDLL"):
		ctypes.WinDLL = lambda *args, **kwargs: MagicMock()
		ctypes.windll = MagicMock()
	for name in ("addonHandler", "api", "globalPluginHandler", "logHandler", "ui", "wx", "gui", "tones", "nvwave"):
		module = types.ModuleType(name)
		module.__getattr__ = lambda attribute, _m=module: Dummy
		sys.modules[name] = module

	def initTranslation():
		# Like NVDA: the translation functions are put in the module that calls this.
		caller = sys._getframe(1).f_globals
		caller["_"] = lambda text: text
		caller["ngettext"] = lambda one, other, count: one if count == 1 else other

	sys.modules["addonHandler"].initTranslation = initTranslation
	sys.modules["globalPluginHandler"].GlobalPlugin = Dummy
	sys.modules["logHandler"].log = MagicMock()
	sys.modules["ui"].message = lambda *args, **kwargs: None
	config = types.ModuleType("config")
	config.conf = _Config()
	config.conf["btBatterytics"] = {}
	sys.modules["config"] = config
	sys.modules["globalVars"] = types.ModuleType("globalVars")
	sys.modules["globalVars"].appArgs = SimpleNamespace(configPath="")
	script_handler = types.ModuleType("scriptHandler")
	script_handler.script = lambda **kwargs: (lambda function: function)
	script_handler.getLastScriptRepeatCount = lambda: 0
	sys.modules["scriptHandler"] = script_handler


_install_stubs()


def _defaults(confspec):
	"""The default value of every setting, from its configuration specification."""
	values = {}
	for name, spec in confspec.items():
		default = re.search(r"default=([^,)]*)", spec).group(1)
		kind = spec.split("(")[0]
		values[name] = (default == "True") if kind == "boolean" else int(default) if kind == "integer" else default.strip("'")
	return values


@pytest.fixture()
def bt(tmp_path):
	"""The modules of the add-on, with default settings and an empty folder for the data."""
	from btBatterytics import bluetooth, dialogs, settings, shared, sounds, stats, statswindow, usage
	import btBatterytics as package

	sys.modules["globalVars"].appArgs.configPath = str(tmp_path)
	config = sys.modules["config"]
	config.conf.clear()
	config.conf["btBatterytics"] = _defaults(settings.confspec)
	usage.UsageTracker.current = None
	shared.plugin = None
	return SimpleNamespace(
		package=package,
		bluetooth=bluetooth,
		dialogs=dialogs,
		settings=settings,
		shared=shared,
		sounds=sounds,
		stats=stats,
		statswindow=statswindow,
		usage=usage,
		conf=config.conf["btBatterytics"],
		folder=tmp_path,
	)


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
	"""A function that makes a device as the scan of the Bluetooth devices gives it."""

	def make(level, rank=None, key="AA", name="Buds", conn_type="Classic"):
		if rank is None:
			rank = bt.bluetooth.CONNECTION_CONNECTED
		return bt.bluetooth.BluetoothDevice(name, level, rank, conn_type, None, key)

	return make
