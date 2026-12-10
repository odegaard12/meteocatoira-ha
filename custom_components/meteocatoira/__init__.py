"""MeteoCatoira: la estación de Catoira como entidades de Home Assistant (solo lectura, sin claves)."""
from datetime import timedelta
import logging
import time

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, INTERVALO_SEG, MAX_EDAD_MIN
from .logica import edad_al_leer, en_directo

_LOGGER = logging.getLogger(__name__)
PLATFORMS = ["sensor", "binary_sensor", "weather", "camera"]


class Coordinador(DataUpdateCoordinator):
    """Lee la web. Si falla un rato, enseña lo último mientras siga siendo válido; si ya no, no disponible."""

    def __init__(self, hass, entry):
        self.url = entry.data["url"]
        self.max_edad = int(entry.options.get("max_edad_min", MAX_EDAD_MIN)) * 60
        self._t0 = time.monotonic()
        self._edad0 = None
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=entry,
                         update_interval=timedelta(seconds=int(entry.options.get("intervalo", INTERVALO_SEG))))

    def edad(self):
        """Antigüedad de la lectura AHORA (la de la última lectura + lo que ha pasado desde que la pedimos)."""
        return None if self._edad0 is None else self._edad0 + int(time.monotonic() - self._t0)

    def en_directo(self):
        return en_directo(self.edad(), self.max_edad)

    async def _async_update_data(self):
        try:
            async with async_get_clientsession(self.hass).get(
                    self.url, timeout=20, headers={"User-Agent": "HomeAssistant-MeteoCatoira/1.1"}) as r:
                r.raise_for_status()
                datos = await r.json(content_type=None)
                cab_age = r.headers.get("Age")
            if not isinstance(datos, dict) or not datos.get("ok"):
                raise ValueError("la web no tiene lectura de la estación")
        except Exception as err:
            # Un tropiezo corto no debe apagar las entidades: se conserva lo último mientras valga.
            if self.data is not None and self.en_directo():
                _LOGGER.debug("No se pudo leer %s (%s); se mantiene el último dato", self.url, err)
                return self.data
            raise UpdateFailed(f"No se pudo leer {self.url}: {err}") from err
        self._edad0 = edad_al_leer(datos, cab_age)
        self._t0 = time.monotonic()
        return datos


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coord = Coordinador(hass, entry)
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
