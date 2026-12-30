"""HA Restart Overlay: loads the overlay script on every frontend page."""

from pathlib import Path
from urllib.parse import urlencode

from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import CONF_IMAGE, DOMAIN

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
URL_BASE = f"/{DOMAIN}"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the script and its GIFs."""
    await hass.http.async_register_static_paths(
        [StaticPathConfig(URL_BASE, str(Path(__file__).parent / "frontend"), True)]
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Load the script on every page, not only on dashboards."""
    integration = await async_get_integration(hass, DOMAIN)
    # The version makes browsers fetch the script again after an update
    query = {"v": str(integration.version)}
    if image := entry.data.get(CONF_IMAGE):
        query["image"] = image
    entry.runtime_data = f"{URL_BASE}/ha-restart-overlay.js?{urlencode(query)}"
    add_extra_js_url(hass, entry.runtime_data)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Stop loading the script."""
    remove_extra_js_url(hass, entry.runtime_data)
    return True
