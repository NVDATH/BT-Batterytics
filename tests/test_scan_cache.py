"""The scan of the Bluetooth devices: the list of the devices of Windows is made again only when it can have changed."""

from types import SimpleNamespace

import pytest

CLASSIC = {"AA": (True, None)}


@pytest.fixture()
def scan(bt, monkeypatch):
	"""The scan with fakes for what Windows says. Returns an object to change what is said and see what was asked."""
	module = bt.bluetooth
	monkeypatch.setattr(module, "_nodes_cache", None)
	state = SimpleNamespace()
	state.listed = 0
	state.classic = dict(CLASSIC)
	state.batteries = {"BTHENUM\\DEV_AA\\1": 80, "BTHLE\\DEV_BB": 50}
	state.fail = False

	def enumerate_nodes():
		state.listed += 1
		if state.fail:
			raise OSError("no list")
		nodes = [
			("AA", "Buds node", "BTHENUM\\DEV_AA\\1", "Classic"),
			("AA", "Buds", "BTHENUM\\DEV_AA", "Classic"),
			("BB", "Mouse", "BTHLE\\DEV_BB", "LE"),
			("CC", "No battery", "BTHLE\\DEV_CC", "LE"),
		]
		return nodes, {"AA": "Buds", "BB": "Mouse", "CC": "No battery"}, {"AA": "BTHENUM\\DEV_AA"}, {"AA": "Classic", "BB": "LE"}

	monkeypatch.setattr(module, "_enumerate_bluetooth_nodes", enumerate_nodes)
	monkeypatch.setattr(module, "_read_battery_percent", lambda instance_id: state.batteries.get(instance_id))
	monkeypatch.setattr(module, "_collect_classic_connection_states", lambda: dict(state.classic))
	monkeypatch.setattr(module, "_read_devnode_status", lambda instance_id: None)
	monkeypatch.setattr(module, "read_device_volumes", lambda devices, max_age=0.0: {})
	state.collect = module.collect_bluetooth_battery
	return state


def _summary(devices):
	return [(d.key, d.name, d.battery, d.sort_rank, d.conn_type) for d in devices]


def test_a_scan_gives_the_devices_that_have_a_battery(bt, scan):
	devices = scan.collect()
	# the root name is used, a node without a battery is left out, connected devices come first
	assert _summary(devices) == [
		("AA", "Buds", 80, bt.bluetooth.CONNECTION_CONNECTED, "Classic"),
		("BB", "Mouse", 50, bt.bluetooth.CONNECTION_UNKNOWN, "LE"),
	]
	assert scan.listed == 1


def test_the_list_is_used_again_but_the_levels_are_read_again(bt, scan):
	scan.collect()
	scan.batteries["BTHENUM\\DEV_AA\\1"] = 70
	del scan.batteries["BTHLE\\DEV_BB"]
	devices = scan.collect(nodes_max_age=300)
	assert scan.listed == 1
	assert _summary(devices) == [("AA", "Buds", 70, bt.bluetooth.CONNECTION_CONNECTED, "Classic")]
	# a device that now reports a battery is found without a new list, as its node was in the list
	scan.batteries["BTHLE\\DEV_CC"] = 30
	assert [d.key for d in scan.collect(nodes_max_age=300)] == ["AA", "CC"]
	assert scan.listed == 1


def test_the_list_is_made_again_when_no_age_is_given_or_when_it_is_too_old(bt, scan):
	scan.collect()
	scan.collect()
	assert scan.listed == 2
	scan.collect(nodes_max_age=300)
	assert scan.listed == 2
	cache = bt.bluetooth._nodes_cache
	bt.bluetooth._nodes_cache = cache._replace(made_at=cache.made_at - 1000)
	scan.collect(nodes_max_age=300)
	assert scan.listed == 3
	# the new list is the one used from now on
	scan.collect(nodes_max_age=300)
	assert scan.listed == 3


def test_a_classic_device_that_was_paired_or_removed_makes_the_list_again(bt, scan):
	scan.collect()
	scan.classic["DD"] = (False, None)
	scan.collect(nodes_max_age=300)
	assert scan.listed == 2
	del scan.classic["DD"]
	scan.collect(nodes_max_age=300)
	assert scan.listed == 3


def test_the_connection_status_is_read_again_with_the_list_used(bt, scan):
	scan.collect()
	scan.classic["AA"] = (False, None)
	devices = scan.collect(nodes_max_age=300)
	assert [(d.key, d.sort_rank) for d in devices] == [
		("BB", bt.bluetooth.CONNECTION_UNKNOWN),
		("AA", bt.bluetooth.CONNECTION_DISCONNECTED),
	]
	assert scan.listed == 1


def test_a_list_that_could_not_be_made_does_not_replace_the_one_in_use(bt, scan):
	scan.collect()
	cache = bt.bluetooth._nodes_cache
	scan.fail = True
	with pytest.raises(OSError):
		scan.collect()
	assert bt.bluetooth._nodes_cache is cache
	scan.fail = False
	assert scan.collect(nodes_max_age=300)
