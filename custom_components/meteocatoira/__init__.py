"""MeteoCatoira: la estación de Catoira como entidades de Home Assistant (solo lectura, sin claves)."""
from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, INTERVALO_SEG

_LOGGER = logging.getLogger(__name__)
PLATFORMS = ["sensor"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    url = entry.data["url"]
    sesion = async_get_clientsession(hass)

    async def _leer():
        try:
            async with sesion.get(url, timeout=20, headers={"User-Agent": "HomeAssistant-MeteoCatoira/1.0"}) as r:
                r.raise_for_status()
                datos = await r.json(content_type=None)
        except Exception as err:
            raise UpdateFailed(f"No se pudo leer {url}: {err}") from err
        if not isinstance(datos, dict) or not datos.get("ok"):
            raise UpdateFailed("Respuesta sin datos")
        return datos

    coord = DataUpdateCoordinator(
        hass, _LOGGER, name=DOMAIN, update_method=_leer,
        update_interval=timedelta(seconds=entry.options.get("intervalo", INTERVALO_SEG)),
    )
    await coord.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coord
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(lambda h, e: h.config_entries.async_reload(e.entry_id)))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return ok
