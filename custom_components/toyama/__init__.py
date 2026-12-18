"""Toyama World Integration."""
from __future__ import annotations

import asyncio
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN, PLATFORMS
from .controller import ToyamaController

_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Toyama component."""
    _LOGGER.debug("Setting up Toyama component.")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Toyama from a config entry."""
    controller = ToyamaController(hass, entry)
    hass.data[DOMAIN] = controller

    async def stop_toyama_controller(event) -> None:
        """Stop the Toyama controller on Home Assistant shutdown."""
        await controller.stop()

    entry.async_on_unload(
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, stop_toyama_controller)
    )
    await controller.setup_devices()

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Clean up legacy 3-tuple device identifiers left behind by 0.1.x
    dev_reg = dr.async_get(hass)
    for device_entry in dr.async_entries_for_config_entry(dev_reg, entry.entry_id):
        if any(
            ident[0] == DOMAIN and len(ident) != 2
            for ident in device_entry.identifiers
        ):
            _LOGGER.info("Removing legacy Toyama device %s", device_entry.id)
            dev_reg.async_remove_device(device_entry.id)

    try:
        if controller.gateway_handler:
            await controller.gateway_handler.request_all_devices_status()
    except asyncio.TimeoutError:
        _LOGGER.error("Toyama devices status request failed.")

    _LOGGER.debug("Toyama component setup complete.")
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        controller = hass.data.pop(DOMAIN, None)
        if controller is not None:
            await controller.stop()
        _LOGGER.debug("Toyama component unloaded.")
    return unload_ok
