"""Config flow for HA Restart Overlay."""

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_IMAGE, DOMAIN


class RestartOverlayConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add the overlay, optionally with an own image."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for an optional image and finish."""
        if user_input is not None:
            return self.async_create_entry(title="HA Restart Overlay", data=user_input)
        return self.async_show_form(
            step_id="user", data_schema=vol.Schema({vol.Optional(CONF_IMAGE): str})
        )
