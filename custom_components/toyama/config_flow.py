"""Config flow for Toyama integration."""
import logging
from typing import Any, Dict, Optional

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo
from toyama_api.api import AuthorizationError, Toyama

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

CONF_ACCESS_TOKEN = "access_token"


def _build_user_schema(include_host: bool) -> vol.Schema:
    """Build the user step schema, including host when not discovered via Zeroconf."""
    fields: Dict[Any, Any] = {
        vol.Required(CONF_USERNAME): str,
        vol.Required(CONF_PASSWORD): str,
    }
    if include_host:
        fields[vol.Required(CONF_HOST)] = str
    return vol.Schema(fields)


def _build_reconfigure_schema(default_host: str, require_auth: bool) -> vol.Schema:
    """Build the reconfigure step schema."""
    fields: Dict[Any, Any] = {
        vol.Required(CONF_HOST, default=default_host): str,
    }
    if require_auth:
        fields[vol.Required(CONF_USERNAME)] = str
        fields[vol.Required(CONF_PASSWORD)] = str
    return vol.Schema(fields)


class ToyamaConfigFlow(ConfigFlow, domain=DOMAIN):
    """Toyama Config Flow."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the config flow."""
        self.data: Dict[str, Any] = {}
        self.title: str = "Toyama HomeAssistant Integration"

    async def async_step_zeroconf(
        self, discovery_info: ZeroconfServiceInfo
    ) -> ConfigFlowResult:
        """Handle zeroconf discovery."""
        self.data[CONF_HOST] = host = discovery_info.host

        await self.async_set_unique_id(discovery_info.properties["Serial"])
        self._abort_if_unique_id_configured(updates={CONF_HOST: host})
        _LOGGER.info("Discovered IP: %s", discovery_info.host)

        return await self.async_step_user()

    async def async_step_user(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> ConfigFlowResult:
        """Handle Toyama login and devices setup."""
        errors: Dict[str, str] = {}
        include_host = CONF_HOST not in self.data
        schema = _build_user_schema(include_host=include_host)

        if user_input is not None:
            if include_host:
                self.data[CONF_HOST] = user_input[CONF_HOST]

            devices = None
            api = None
            try:
                api = Toyama(
                    username=user_input[CONF_USERNAME],
                    password=user_input[CONF_PASSWORD],
                )
                await api.login()
                devices = await api.get_devices()
            except AuthorizationError:
                errors["base"] = "invalid_auth"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error during Toyama login/setup")
                errors["base"] = "unknown"

            if not errors:
                if devices and api is not None:
                    self.data[CONF_ACCESS_TOKEN] = api.access_token
                    self.data["device_data"] = [device.__dict__ for device in devices]
                    return self.async_create_entry(
                        title=self.title,
                        data=self.data,
                    )
                errors["base"] = "no_devices"

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> ConfigFlowResult:
        """Handle reconfiguration to refresh device names/list or update gateway IP."""
        errors: Dict[str, str] = {}
        reconfigure_entry = self._get_reconfigure_entry()
        current_host = reconfigure_entry.data.get(CONF_HOST, "")
        existing_token = reconfigure_entry.data.get(CONF_ACCESS_TOKEN)

        require_auth = not existing_token
        if user_input is None and existing_token:
            try:
                token_api = Toyama(access_token=existing_token)
                require_auth = not await token_api.is_token_valid()
            except Exception:  # noqa: BLE001
                require_auth = True

        if user_input is not None:
            devices = None
            api = None
            try:
                if CONF_USERNAME in user_input and CONF_PASSWORD in user_input:
                    api = Toyama(
                        username=user_input[CONF_USERNAME],
                        password=user_input[CONF_PASSWORD],
                    )
                    await api.login()
                else:
                    api = Toyama(access_token=existing_token)
                devices = await api.get_devices()
            except AuthorizationError:
                errors["base"] = "invalid_auth"
                require_auth = True
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error during Toyama reconfigure")
                errors["base"] = "unknown"
                require_auth = True

            if not errors:
                if devices and api is not None:
                    return self.async_update_reload_and_abort(
                        reconfigure_entry,
                        data_updates={
                            CONF_HOST: user_input[CONF_HOST],
                            CONF_ACCESS_TOKEN: api.access_token,
                            "device_data": [device.__dict__ for device in devices],
                        },
                    )
                errors["base"] = "no_devices"

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_build_reconfigure_schema(
                default_host=current_host,
                require_auth=require_auth,
            ),
            errors=errors,
        )
