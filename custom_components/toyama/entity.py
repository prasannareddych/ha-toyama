"""Base entity for Toyama integration."""
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity
from toyama_api.gateway import GatewayDevice

from .const import DOMAIN, MANUFACTURER, MODEL, VERSION


class ToyamaEntity(Entity):
    """Base representation of a Toyama entity."""

    def __init__(self, device: GatewayDevice) -> None:
        """Initialize the Toyama entity."""
        self._device = device
        self._device.set_callback(self._handle_update)

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information."""
        return DeviceInfo(
            name=self._device.name,
            manufacturer=MANUFACTURER,
            model=MODEL,
            sw_version=VERSION,
            suggested_area=self._device.room,
            identifiers={(DOMAIN, f"{self._device.room}_{self._device.name}")},
        )

    @property
    def unique_id(self) -> str:
        """Return unique id."""
        return self._device.unique_id

    @property
    def name(self) -> str:
        """Return the name of the entity."""
        return self._device.name

    @property
    def available(self) -> bool:
        """Return if the entity is available."""
        return self._device.gateway_handler.connected

    def _handle_update(self, new_state) -> None:
        """Handle state updates from the device."""
        raise NotImplementedError
