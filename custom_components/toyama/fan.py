"""Fan platform for Toyama integration."""
import logging
from typing import Optional

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from toyama_api.gateway import SPEED_MAP, GatewayDevice

from .const import DOMAIN
from .entity import ToyamaEntity

_LOGGER = logging.getLogger(__name__)

SPEED_MAP_REVERSED = {v: k for k, v in SPEED_MAP.items()}


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Toyama fans."""
    controller = hass.data.get(DOMAIN)
    if not controller:
        _LOGGER.error("Toyama controller not found.")
        return
    devices = controller.devices
    fans = [ToyamaFan(device) for device in devices if device.is_fan]
    async_add_entities(fans)


class ToyamaFan(ToyamaEntity, FanEntity):
    """Representation of a Toyama Fan."""

    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.TURN_ON
        | FanEntityFeature.TURN_OFF
    )

    def __init__(self, device: GatewayDevice) -> None:
        """Initialize the fan."""
        super().__init__(device)
        self.last_state: Optional[int] = None

    @property
    def is_on(self) -> bool:
        """Return true if the fan is on."""
        return bool(self._device.state and self._device.state > 0)

    @property
    def percentage(self) -> int:
        """Return the current speed percentage of the fan."""
        return self._device.state or 0

    async def async_turn_on(
        self,
        percentage: Optional[int] = None,
        preset_mode: Optional[str] = None,
        **kwargs,
    ) -> None:
        """Turn the fan on."""
        if percentage is not None:
            updated = await self._set_speed_percentage(percentage)
        elif self.last_state:
            updated = await self._device.set_speed(self.last_state)
        else:
            updated = await self._device.on()
        if not updated:
            _LOGGER.error("Failed to turn on fan %s", self._device.name)

    async def async_turn_off(self, **kwargs) -> None:
        """Turn the fan off."""
        self.last_state = self._device.state
        if not await self._device.off():
            _LOGGER.error("Failed to turn off fan %s", self._device.name)

    async def async_set_percentage(self, percentage: int) -> None:
        """Set the speed percentage of the fan."""
        if not await self._set_speed_percentage(percentage):
            _LOGGER.error("Failed to set speed for fan %s", self._device.name)

    async def _set_speed_percentage(self, percentage: int) -> bool:
        """Map percentage to device speed and send update."""
        value = max((key for key in SPEED_MAP if key <= percentage), default=0)
        return bool(await self._device.set_speed(value))

    def _handle_update(self, new_state) -> None:
        """Handle state updates from the device."""
        mapped_state = SPEED_MAP_REVERSED.get(new_state)
        if mapped_state is None:
            _LOGGER.warning(
                "Received unknown fan state %s for %s", new_state, self._device.name
            )
            return
        if self._device.state != mapped_state:
            self._device.state = mapped_state
            _LOGGER.debug(
                "%s changed state to %s", self._device.name, self._device.state
            )
            self.async_write_ha_state()
