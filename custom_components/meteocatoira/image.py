from datetime import datetime, timezone
from urllib.parse import parse_qs, urlparse

from homeassistant.components.image import ImageEntity

from .const import DOMAIN
from .entidad import Base


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Foto(hass, hass.data[DOMAIN][entry.entry_id], entry)])


class Foto(Base, ImageEntity):
    """Foto de la webcam de Catoira (la misma del widget de la web)."""
    _attr_name = "Webcam"

    def __init__(self, hass, coord, entry):
        Base.__init__(self, coord, entry, "webcam")
        ImageEntity.__init__(self, hass)
        self._poner()

    def _poner(self):
        url = (self.coordinator.data or {}).get("foto")
        self._attr_image_url = url or None
        try:
            ts = int(parse_qs(urlparse(url).query)["v"][0])
            self._attr_image_last_updated = datetime.fromtimestamp(ts, timezone.utc)
        except Exception:
            self._attr_image_last_updated = datetime.now(timezone.utc)

    def _handle_coordinator_update(self):
        self._poner()
        super()._handle_coordinator_update()

    @property
    def available(self):
        return super().available and bool(self._attr_image_url)
