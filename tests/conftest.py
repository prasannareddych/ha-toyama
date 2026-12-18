"""Test fixtures and minimal stubs for homeassistant and toyama_api."""
from enum import IntFlag
import sys
import types
from unittest.mock import MagicMock


def _install_stubs() -> None:
    if "homeassistant" in sys.modules:
        return

    # Minimal voluptuous stub
    vol = types.ModuleType("voluptuous")

    class Schema:
        def __init__(self, schema):
            self.schema = schema

    class Required:
        def __init__(self, key, default=None):
            self.key = key
            self.default = default

        def __hash__(self):
            return hash(self.key)

        def __eq__(self, other):
            return isinstance(other, Required) and self.key == other.key

    vol.Schema = Schema
    vol.Required = Required

    # Minimal homeassistant stubs
    ha = types.ModuleType("homeassistant")
    ha_const = types.ModuleType("homeassistant.const")
    ha_const.CONF_HOST = "host"
    ha_const.CONF_PASSWORD = "password"
    ha_const.CONF_USERNAME = "username"
    ha_const.EVENT_HOMEASSISTANT_STOP = "homeassistant_stop"

    ha_core = types.ModuleType("homeassistant.core")
    ha_core.HomeAssistant = MagicMock

    ha_config_entries = types.ModuleType("homeassistant.config_entries")

    class ConfigFlow:
        def __init_subclass__(cls, **kwargs):
            pass

    ha_config_entries.ConfigEntry = MagicMock
    ha_config_entries.ConfigFlow = ConfigFlow
    ha_config_entries.ConfigFlowResult = dict

    ha_helpers = types.ModuleType("homeassistant.helpers")
    ha_device_registry = types.ModuleType("homeassistant.helpers.device_registry")
    ha_device_registry.DeviceInfo = dict

    ha_entity = types.ModuleType("homeassistant.helpers.entity")

    class Entity:
        def async_write_ha_state(self) -> None:
            pass

    ha_entity.Entity = Entity

    ha_entity_platform = types.ModuleType("homeassistant.helpers.entity_platform")
    ha_entity_platform.AddEntitiesCallback = MagicMock

    ha_event = types.ModuleType("homeassistant.helpers.event")
    ha_event.async_track_time_interval = MagicMock(return_value=MagicMock())

    ha_typing = types.ModuleType("homeassistant.helpers.typing")
    ha_typing.ConfigType = dict

    ha_service_info = types.ModuleType("homeassistant.helpers.service_info")
    ha_zeroconf_info = types.ModuleType("homeassistant.helpers.service_info.zeroconf")
    ha_zeroconf_info.ZeroconfServiceInfo = MagicMock

    ha_components = types.ModuleType("homeassistant.components")
    ha_zeroconf = types.ModuleType("homeassistant.components.zeroconf")
    ha_zeroconf.async_get_instance = MagicMock()

    ha_switch = types.ModuleType("homeassistant.components.switch")

    class SwitchDeviceClass:
        SWITCH = "switch"

    class SwitchEntity(Entity):
        pass

    ha_switch.SwitchDeviceClass = SwitchDeviceClass
    ha_switch.SwitchEntity = SwitchEntity

    ha_fan = types.ModuleType("homeassistant.components.fan")

    class FanEntityFeature(IntFlag):
        SET_SPEED = 1
        TURN_ON = 8
        TURN_OFF = 16

    class FanEntity(Entity):
        pass

    ha_fan.FanEntity = FanEntity
    ha_fan.FanEntityFeature = FanEntityFeature

    # Minimal toyama_api stubs
    toyama_api = types.ModuleType("toyama_api")
    toyama_api_api = types.ModuleType("toyama_api.api")

    class AuthorizationError(Exception):
        pass

    toyama_api_api.AuthorizationError = AuthorizationError
    toyama_api_api.Toyama = MagicMock

    toyama_api_gateway = types.ModuleType("toyama_api.gateway")
    toyama_api_gateway.SPEED_MAP = {0: 0, 25: 1, 50: 2, 75: 3, 100: 4}
    toyama_api_gateway.GatewayDevice = MagicMock
    toyama_api_gateway.GatewayHandler = MagicMock

    modules = {
        "voluptuous": vol,
        "homeassistant": ha,
        "homeassistant.const": ha_const,
        "homeassistant.core": ha_core,
        "homeassistant.config_entries": ha_config_entries,
        "homeassistant.helpers": ha_helpers,
        "homeassistant.helpers.device_registry": ha_device_registry,
        "homeassistant.helpers.entity": ha_entity,
        "homeassistant.helpers.entity_platform": ha_entity_platform,
        "homeassistant.helpers.event": ha_event,
        "homeassistant.helpers.typing": ha_typing,
        "homeassistant.helpers.service_info": ha_service_info,
        "homeassistant.helpers.service_info.zeroconf": ha_zeroconf_info,
        "homeassistant.components": ha_components,
        "homeassistant.components.zeroconf": ha_zeroconf,
        "homeassistant.components.switch": ha_switch,
        "homeassistant.components.fan": ha_fan,
        "toyama_api": toyama_api,
        "toyama_api.api": toyama_api_api,
        "toyama_api.gateway": toyama_api_gateway,
    }
    sys.modules.update(modules)


_install_stubs()
