"""Switch platform for Toyama integration."""
import logging
from typing import List

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from toyama_api.gateway import GatewayDevice

from .const import DOMAIN
from .entity import ToyamaEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Toyama switches."""
    controller = hass.data.get(DOMAIN)
    if not controller:
        _LOGGER.error("Toyama controller not found.")
        return
    devices: List[GatewayDevice] = controller.devices
    switches = [ToyamaSwitch(device) for device in devices if device.is_switch]
    async_add_entities(switches)


class ToyamaSwitch(ToyamaEntity, SwitchEntity):
    """Representation of a Toyama Switch."""

    _attr_device_class = SwitchDeviceClass.SWITCH

    @property
    def is_on(self) -> bool:
        """Return true if the switch is on."""
        return bool(self._device.state and self._device.state > 0)

    async def async_turn_on(self, **kwargs) -> None:
        """Turn the switch on."""
        if not await self._device.on():
            _LOGGER.error("Failed to turn on switch %s", self._device.name)

    async def async_turn_off(self, **kwargs) -> None:
        """Turn the switch off."""
        if not await self._device.off():
            _LOGGER.error("Failed to turn off switch %s", self._device.name)

    def _handle_update(self, new_state) -> None:
        """Handle state updates from the device."""
        if self._device.state != new_state:
            self._device.state = new_state
            _LOGGER.debug("%s changed state to %s", self._device.name, new_state)
            self.async_write_ha_state()
