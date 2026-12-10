from homeassistant.components.camera import Camera
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN
from .entidad import Base


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Webcam(hass.data[DOMAIN][entry.entry_id], entry)])


class Webcam(Base, Camera):
    """Foto de la webcam de Catoira (la misma del widget de la web). Se ve en cualquier tarjeta de cámara."""
    _attr_name = "Webcam"

    def __init__(self, coord, entry):
        Base.__init__(self, coord, entry, "webcam")
        Camera.__init__(self)

    @property
    def available(self):
        return super().available and bool((self.coordinator.data or {}).get("foto"))

    async def async_camera_image(self, width=None, height=None):
        url = (self.coordinator.data or {}).get("foto")
        if not url:
            return None
        try:
            async with async_get_clientsession(self.hass).get(url, timeout=15) as r:
                r.raise_for_status()
                return await r.read()
        except Exception:
            return None
