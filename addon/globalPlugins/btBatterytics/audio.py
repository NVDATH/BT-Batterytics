"""The volume of the audio output of Bluetooth devices (headphones, speakers), read from Windows.

NVDA brings pycaw (and comtypes), so nothing has to be installed. Windows has an audio endpoint for each
audio device, with a name like "Headphones (Rose Stereo)": it is matched with the name of the Bluetooth device.
"""

from __future__ import annotations

import gc
import time

import logHandler

log = logHandler.log

# The failure to read the volumes is logged once (at the debug level), not at every scan.
_failure_logged = False
# The names of the audio endpoints already read: {id of the endpoint: (time, name)}. Reading a name takes tens of
# milliseconds, and the name of an endpoint changes very seldom (when the user renames it in Windows).
_name_cache: dict[str, tuple[float, str]] = {}
_NAME_CACHE_SECONDS = 10 * 60
# The keys of the properties of an audio endpoint (as pycaw writes them) that hold its name.
_FRIENDLY_NAME_KEY = "{A45C254E-DF1C-4EFD-8020-67D146A850E0} 14"
_DEVICE_DESC_KEY = "{A45C254E-DF1C-4EFD-8020-67D146A850E0} 2"
# The fast way of reading failed: logged once, not at every scan.
_fast_failure_logged = False
# The volumes read last: (time, the keys of the devices asked about, the volumes). A scan that does not need the
# latest volume (the report, when it does not say the volume) can use them instead of reading again.
_cache: tuple[float, frozenset, dict] | None = None


def _normalise(name: str | None) -> str:
	return " ".join((name or "").casefold().split())


def match_endpoints(device_names: dict[str, str], endpoint_names: list[str]) -> dict[str, list[int]]:
	"""For each device key, the positions in endpoint_names of the endpoints that belong to the device.

	An endpoint belongs to a device when its name contains the name of the device. If the names of two devices
	both fit (for example "Rose" and "Rose Pro"), the endpoint belongs to the one with the longest name.
	Devices with the same name cannot be told apart: none of them gets an endpoint.
	"""
	names = {key: _normalise(name) for key, name in device_names.items()}
	counts: dict[str, int] = {}
	for name in names.values():
		counts[name] = counts.get(name, 0) + 1
	wanted = {key: name for key, name in names.items() if name and counts[name] == 1}
	matches: dict[str, list[int]] = {}
	for position, endpoint in enumerate(endpoint_names):
		text = _normalise(endpoint)
		fits = [(len(name), key) for key, name in wanted.items() if name in text]
		if fits:
			matches.setdefault(max(fits)[1], []).append(position)
	return matches


def read_device_volumes(devices: list[tuple[str, str]], max_age: float = 0.0) -> dict[str, tuple[int, bool]]:
	"""The volume (percent) and the mute state of the audio output of each device: {key: (volume, muted)}.

	devices is a list of (key, name). A device with no active audio output is not in the result. Nothing is
	raised: if Windows or pycaw cannot be used, the result is empty. Call it from a background thread.

	With max_age (seconds) above 0, the volumes read less than that long ago are given again, if they were read
	for all these devices. Reading them takes time, so this is for the scans that do not need the latest volume.
	"""
	global _failure_logged, _cache
	if not devices:
		return {}
	keys = frozenset(key for key, name in devices)
	cached = _cache
	if max_age > 0 and cached is not None and time.monotonic() - cached[0] <= max_age and keys <= cached[1]:
		return {key: value for key, value in cached[2].items() if key in keys}
	try:
		volumes = _read(devices)
	except Exception:
		if not _failure_logged:
			_failure_logged = True
			log.debugWarning("BT-Batterytics: could not read the volume of the audio devices", exc_info=True)
		return {}
	_cache = (time.monotonic(), keys, volumes)
	return volumes


def _read(devices):
	import comtypes
	from pycaw.constants import AudioDeviceState
	from pycaw.utils import AudioUtilities

	# The scans run in background threads, which have not started COM.
	started = False
	try:
		comtypes.CoInitializeEx(comtypes.COINIT_MULTITHREADED)
		started = True
	except OSError:
		# The thread has COM already, with another mode: use it as it is.
		pass
	try:
		try:
			return _read_fast(devices, AudioUtilities)
		except Exception as error:
			global _fast_failure_logged
			if not _fast_failure_logged:
				_fast_failure_logged = True
				log.info(
					f"BT-Batterytics: the fast way to read the volumes failed, using the list of pycaw: {error!r}",
				)
		return _read_endpoints(devices, AudioUtilities, AudioDeviceState)
	finally:
		# The COM objects are freed when the functions that used them return. This only catches the few that are in
		# a cycle of references, and only among the young objects: a full collection looks at every object of NVDA,
		# and took 60 to 150 milliseconds, most of the time of reading the volumes.
		gc.collect(1)
		if started:
			comtypes.CoUninitialize()


def _property_text(store, key) -> str:
	value = store.GetValue(key)
	try:
		return str(value.GetValue() or "")
	finally:
		value.clear()


def _endpoint_name(device, read_flag) -> str:
	"""The name of an audio endpoint, as pycaw's FriendlyName gives it, reading one property instead of all.

	pycaw reads every property of every endpoint it lists, which takes most of the time. The keys of the
	properties are cheap to list: only the value of the name is read.
	"""
	store = device.OpenPropertyStore(read_flag)
	if store is None:
		return ""
	description = None
	for index in range(store.GetCount()):
		key = store.GetAt(index)
		text = str(key).upper()
		if text == _FRIENDLY_NAME_KEY:
			return _property_text(store, key)
		if text == _DEVICE_DESC_KEY:
			description = key
	# Like pycaw: the description when there is no friendly name.
	return _property_text(store, description) if description is not None else ""


def _read_fast(devices, AudioUtilities):
	"""The volumes like _read_endpoints, but listing the audio outputs without the AudioDevice objects of pycaw.

	It only uses what pycaw gives for the same purpose (the enumerator and the interface of the volume), and
	raises if the names of the outputs cannot be read, so that the caller falls back to _read_endpoints.
	"""
	import comtypes
	from pycaw.api.endpointvolume import IAudioEndpointVolume
	from pycaw.constants import DEVICE_STATE, STGM, EDataFlow, ERole

	enumerator = AudioUtilities.GetDeviceEnumerator()
	collection = enumerator.EnumAudioEndpoints(EDataFlow.eRender.value, DEVICE_STATE.ACTIVE.value)
	count = collection.GetCount() if collection is not None else 0
	endpoints = [
		endpoint for endpoint in (collection.Item(index) for index in range(count)) if endpoint is not None
	]
	names = []
	now = time.monotonic()
	for endpoint in endpoints:
		endpoint_id = endpoint.GetId()
		known = _name_cache.get(endpoint_id)
		if known is not None and now - known[0] <= _NAME_CACHE_SECONDS:
			names.append(known[1])
			continue
		name = _endpoint_name(endpoint, STGM.STGM_READ.value)
		if name:
			_name_cache[endpoint_id] = (now, name)
		names.append(name)
	if endpoints and not any(names):
		raise RuntimeError("the names of the audio outputs could not be read")
	matches = match_endpoints(dict(devices), names)
	default_id = None
	volumes: dict[str, tuple[int, bool]] = {}
	for key, positions in matches.items():
		try:
			chosen = endpoints[positions[0]]
			if len(positions) > 1:
				# With two outputs (for example music and calls), the one Windows plays on is preferred.
				if default_id is None:
					try:
						default = enumerator.GetDefaultAudioEndpoint(
							EDataFlow.eRender.value,
							ERole.eMultimedia.value,
						)
						default_id = default.GetId()
					except Exception:
						default_id = ""
				chosen = next((endpoints[i] for i in positions if endpoints[i].GetId() == default_id), chosen)
			interface = chosen.Activate(IAudioEndpointVolume._iid_, comtypes.CLSCTX_ALL, None)
			volume = interface.QueryInterface(IAudioEndpointVolume)
			volumes[key] = (round(volume.GetMasterVolumeLevelScalar() * 100), bool(volume.GetMute()))
		except Exception:
			continue
	return volumes


def _active_outputs(AudioUtilities, AudioDeviceState):
	"""The active audio outputs, and whether the list was asked to hold only outputs (else it can hold inputs)."""
	try:
		from pycaw.constants import DEVICE_STATE, EDataFlow

		# The newer pycaw can list only the active outputs. This is much faster: pycaw reads all the properties of
		# every endpoint it lists, and the list of all of them also holds the inputs and the devices that are gone.
		outputs = AudioUtilities.GetAllDevices(EDataFlow.eRender.value, DEVICE_STATE.ACTIVE.value)
		return [endpoint for endpoint in outputs if endpoint is not None], True
	except (TypeError, ImportError):
		# The older pycaw (20240210, for example) takes no parameters and lists every endpoint.
		everything = AudioUtilities.GetAllDevices()
		return [e for e in everything if e is not None and e.state == AudioDeviceState.Active], False


def _read_endpoints(devices, AudioUtilities, AudioDeviceState):
	endpoints, only_outputs = _active_outputs(AudioUtilities, AudioDeviceState)
	matches = match_endpoints(dict(devices), [str(endpoint.FriendlyName or "") for endpoint in endpoints])
	if not matches:
		return {}
	try:
		default = AudioUtilities.GetSpeakers()
		default_id = default.id if default is not None else None
	except Exception:
		default_id = None
	volumes: dict[str, tuple[int, bool]] = {}
	for key, positions in matches.items():
		try:
			# Only the outputs: a headset also has a microphone, with a similar name.
			outputs = [
				endpoints[position]
				for position in positions
				if only_outputs or AudioUtilities.GetEndpointDataFlow(endpoints[position].id, 1) == 0
			]
			if not outputs:
				continue
			# With two outputs (for example music and calls), the one Windows plays on is preferred.
			chosen = next((endpoint for endpoint in outputs if endpoint.id == default_id), outputs[0])
			volume = chosen.EndpointVolume
			volumes[key] = (round(volume.GetMasterVolumeLevelScalar() * 100), bool(volume.GetMute()))
		except Exception:
			continue
	return volumes
