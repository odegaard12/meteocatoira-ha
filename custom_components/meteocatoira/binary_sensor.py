from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.const import EntityCategory

from .const import DOMAIN
from .entidad import Base


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([EnDirecto(hass.data[DOMAIN][entry.entry_id], entry)])


class EnDirecto(Base, BinarySensorEntity):
    """Encendido = la estación está mandando datos. Apagado = lleva más del tiempo elegido sin mandarlos."""
    _attr_name = "Estación en directo"
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coord, entry):
        super().__init__(coord, entry, "en_directo")

    @property
    def is_on(self):
        return self.coordinator.en_directo()
