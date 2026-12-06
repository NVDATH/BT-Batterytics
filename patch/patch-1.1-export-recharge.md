# Patch 1.1: recharge rise 22, export keys (Control+E / Control+Shift+E)
Files to open: usage.py, statswindow.py, test_usage.py, test_stats.py, readme.md, changelog.md

@@@ PATCH 1/10 | usage.py | Recharge rise 22 points
@@@ OLD
_USAGE_RECHARGE_RISE = 15
@@@ NEW
# 22 and not less: some devices report a jump of 20 points that comes back, which is not a recharge.
_USAGE_RECHARGE_RISE = 22
@@@ END

@@@ PATCH 2/10 | statswindow.py | Export scope defaults to the current device
@@@ OLD
		self._exportScope = "all"
@@@ NEW
		self._exportScope = "device"
@@@ END

@@@ PATCH 3/10 | statswindow.py | Control+E exports the current device, Control+Shift+E all rows
@@@ OLD
		elif control and not evt.ShiftDown() and keyCode == ord("E"):
			menu = self._exportMenu(statsList)
			statsList.PopupMenu(menu)
			menu.Destroy()
@@@ NEW
		elif control and keyCode == ord("E"):
			# Control+E exports the current device, Control+Shift+E all the rows of the list.
			self._popupExportMenu(statsList, "all" if evt.ShiftDown() else "device")
@@@ END

@@@ PATCH 4/10 | statswindow.py | Export menu opens with the scope of the key
@@@ OLD
	def _exportMenu(self, statsList):
		menu = wx.Menu()
@@@ NEW
	def _popupExportMenu(self, statsList, scope=None):
		"""Show the Export menu, with the scope of the key that opened it checked."""
		if scope is not None:
			self._exportScope = scope
		menu = self._exportMenu(statsList)
		statsList.PopupMenu(menu)
		menu.Destroy()

	def _chooseExportScope(self, statsList, scope):
		"""Another scope was chosen in the Export menu: show the menu again, so that a format can be chosen."""
		self._exportScope = scope
		wx.CallAfter(self._popupExportMenu, statsList)

	def _exportMenu(self, statsList):
		menu = wx.Menu()
@@@ END

@@@ PATCH 5/10 | statswindow.py | Choosing a scope shows the Export menu again
@@@ OLD
			self.Bind(wx.EVT_MENU, lambda e, scope=scope: setattr(self, "_exportScope", scope), item)
@@@ NEW
			self.Bind(wx.EVT_MENU, lambda e, scope=scope: self._chooseExportScope(statsList, scope), item)
@@@ END

@@@ PATCH 6/10 | test_usage.py | Test: a jump of 20 points is not a recharge
@@@ OLD
def test_the_last_reading_before_a_recharge_is_the_lowest_level_of_the_cycle(bt, device):
@@@ NEW
def test_a_jump_of_twenty_points_is_not_a_recharge(bt, device):
	tracker = bt.usage.UsageTracker()
	t = 1_000_000.0
	for step, level in enumerate((100, 90, 90, 80, 80, 70, 70, 70)):
		tracker.update([device(level)], now=t + step * 600)
	# the level comes back by 20 points (a device that reports a wrong level for a while): the cycle goes on
	tracker.update([device(90)], now=t + 8 * 600)
	assert tracker._data["AA"]["history"] == []
	assert tracker._data["AA"]["start_level"] == 100
	# 22 points above the lowest level is a recharge
	tracker.update([device(92)], now=t + 9 * 600)
	record = tracker._data["AA"]["history"][-1]
	assert (record["from"], record["to"]) == (100, 70)


def test_the_last_reading_before_a_recharge_is_the_lowest_level_of_the_cycle(bt, device):
@@@ END

@@@ PATCH 7/10 | test_stats.py | Test: export keys choose the scope
@@@ OLD
def test_nothing_moves_without_the_manual_sort(bt, window):
@@@ NEW
class _Key:
	"""A key event of the statistics lists: the list, the key code and whether Shift is down."""

	def __init__(self, statsList, keyCode, shift=False):
		self.statsList = statsList
		self.keyCode = keyCode
		self.shift = shift
		self.skipped = False

	def GetEventObject(self):
		return self.statsList

	def GetKeyCode(self):
		return self.keyCode

	def ControlDown(self):
		return True

	def AltDown(self):
		return False

	def ShiftDown(self):
		return self.shift

	def HasAnyModifiers(self):
		return True

	def Skip(self):
		self.skipped = True


def test_control_e_exports_the_current_device_and_control_shift_e_all_the_rows(bt, window, monkeypatch):
	opened = []
	dialog = window.dialog
	dialog._popupExportMenu = lambda statsList, scope=None: opened.append(scope)
	dialog._onKeyDown(_Key(dialog.summaryList, ord("E")))
	dialog._onKeyDown(_Key(dialog.summaryList, ord("E"), shift=True))
	assert opened == ["device", "all"]
	# choosing a scope in the menu shows the menu again
	monkeypatch.setattr(bt.statswindow, "wx", SimpleNamespace(CallAfter=lambda function, *args: function(*args)))
	dialog._exportScope = "device"
	dialog._chooseExportScope(dialog.summaryList, "selected")
	assert dialog._exportScope == "selected" and opened[-1] is None


def test_nothing_moves_without_the_manual_sort(bt, window):
@@@ END

@@@ PATCH 8/10 | readme.md | Readme: recharge rise 22 points
@@@ OLD
A recharge is detected when the battery is at least 15 percentage points above the lowest level seen in the current cycle. This also works for devices that never reach 100%.
@@@ NEW
A recharge is detected when the battery is at least 22 percentage points above the lowest level seen in the current cycle. The margin is wide on purpose: some devices report a level that jumps up by 20 points for a while and comes back, and that is not a recharge. This also works for devices that never reach 100%.
@@@ END

@@@ PATCH 9/10 | readme.md | Readme: export keys
@@@ OLD
**Control+E** opens the Export menu. It has these parts:

- **What to export** — The selected rows, the current device, or all rows of the list. The checked choice is in use.
@@@ NEW
**Control+E** opens the Export menu for the current device, and **Control+Shift+E** opens it for all the rows of the list. It has these parts:

- **What to export** — The selected rows, the current device, or all rows of the list. The menu opens with the choice of the key you pressed checked. Choosing another one shows the menu again, so that you can then choose the format. In the Export submenu of the context menu, the checked choice is the one used last (the current device at first).
@@@ END

@@@ PATCH 10/10 | changelog.md | Changelog: recharge rise and export keys
@@@ OLD
## 1.1.0
@@@ NEW
## 1.1.0

- A recharge is now detected when the battery rises at least 22 points above the lowest level of the cycle (it was 15), so that a level that jumps up by 20 points for a while and comes back does not split a cycle in two.
- Export: Control+E exports the current device and Control+Shift+E all the rows of the list. The Export menu opens with the choice of the key checked, and the current device is the default in the context menu.
@@@ END

