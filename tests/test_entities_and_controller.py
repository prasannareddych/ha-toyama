"""Unit tests for the Toyama custom integration."""
import asyncio
import logging
from pathlib import Path
import sys
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from custom_components.toyama import config_flow
from custom_components.toyama.const import DOMAIN
from custom_components.toyama.controller import ToyamaController
from custom_components.toyama.fan import ToyamaFan
from custom_components.toyama.switch import ToyamaSwitch


def _make_device(name: str = "Ceiling Fan", room: str = "Living Room", state: int = 0):
    device = MagicMock()
    device.name = name
    device.room = room
    device.state = state
    device.unique_id = "board1_1"
    device.gateway_handler.connected = True
    device.on = AsyncMock(return_value=True)
    device.off = AsyncMock(return_value=True)
    device.set_speed = AsyncMock(return_value=True)
    return device


def test_switch_entity_metadata_and_toggle():
    device = _make_device(name="Main Light", room="Kitchen", state=0)
    switch = ToyamaSwitch(device)

    assert not hasattr(switch, "entity_id")
    assert switch.unique_id == "board1_1"
    assert switch.name == "Main Light"
    assert switch.device_info["identifiers"] == {(DOMAIN, "Kitchen_Main Light")}
    assert switch.is_on is False

    switch._handle_update(1)
    assert switch.is_on is True


def test_fan_turn_on_percentage_does_not_log_error(caplog):
    device = _make_device()
    fan = ToyamaFan(device)

    with caplog.at_level(logging.ERROR):
        asyncio.run(fan.async_turn_on(percentage=50))

    device.set_speed.assert_awaited_once_with(50)
    assert "Failed to turn on fan" not in caplog.text


def test_fan_handle_update_ignores_unknown_state(caplog):
    device = _make_device(state=25)
    fan = ToyamaFan(device)

    with caplog.at_level(logging.WARNING):
        fan._handle_update(999)

    assert device.state == 25
    assert "Received unknown fan state" in caplog.text


def test_controller_instances_do_not_share_lists():
    hass = MagicMock()
    entry1 = MagicMock()
    entry2 = MagicMock()

    c1 = ToyamaController(hass, entry1)
    c2 = ToyamaController(hass, entry2)
    c1.devices.append(MagicMock())

    assert c2.devices == []
    assert c2.device_dict == {}


def test_controller_get_ip_without_zeroconf_keys():
    hass = MagicMock()
    entry = MagicMock()
    entry.discovery_keys = {}
    controller = ToyamaController(hass, entry)

    result = asyncio.run(controller._get_toyama_ip())
    assert result is None


def test_config_flow_stores_access_token_and_reconfigures():
    flow = config_flow.ToyamaConfigFlow()
    flow.async_create_entry = MagicMock(side_effect=lambda **kw: {"type": "create_entry", **kw})
    flow.async_show_form = MagicMock(side_effect=lambda **kw: {"type": "form", **kw})

    fake_device = MagicMock()
    fake_device.__dict__ = {"id": 1, "name": "Light 1"}

    fake_api = MagicMock()
    fake_api.access_token = "tok_123"
    fake_api.login = AsyncMock()
    fake_api.get_devices = AsyncMock(return_value=[fake_device])
    fake_api.is_token_valid = AsyncMock(return_value=True)

    with patch.object(config_flow, "Toyama", return_value=fake_api):
        res = asyncio.run(
            flow.async_step_user(
                {"username": "u@example.com", "password": "secret", "host": "192.168.1.10"}
            )
        )

    assert res["type"] == "create_entry"
    assert res["data"]["access_token"] == "tok_123"
    assert res["data"]["host"] == "192.168.1.10"
    assert res["data"]["device_data"] == [{"id": 1, "name": "Light 1"}]

    # Reconfigure with valid token should not require username/password
    reconfig_entry = MagicMock()
    reconfig_entry.data = {"host": "192.168.1.10", "access_token": "tok_123"}
    flow._get_reconfigure_entry = MagicMock(return_value=reconfig_entry)
    flow.async_update_reload_and_abort = MagicMock(
        side_effect=lambda entry, **kw: {"type": "abort", **kw}
    )

    with patch.object(config_flow, "Toyama", return_value=fake_api):
        form_res = asyncio.run(flow.async_step_reconfigure())
        assert form_res["type"] == "form"
        schema_keys = {k.key for k in form_res["data_schema"].schema}
        assert schema_keys == {"host"}

        updated_device = MagicMock()
        updated_device.__dict__ = {"id": 1, "name": "Renamed Light"}
        fake_api.get_devices = AsyncMock(return_value=[updated_device])

        abort_res = asyncio.run(flow.async_step_reconfigure({"host": "192.168.1.11"}))

    assert abort_res["type"] == "abort"
    assert abort_res["data_updates"]["host"] == "192.168.1.11"
    assert abort_res["data_updates"]["device_data"] == [{"id": 1, "name": "Renamed Light"}]

