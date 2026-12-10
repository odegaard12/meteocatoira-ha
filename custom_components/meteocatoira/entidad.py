from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


class Base(CoordinatorEntity):
    """Todas las entidades cuelgan del mismo dispositivo: la estación."""
    _attr_has_entity_name = True

    def __init__(self, coord, entry, clave):
        super().__init__(coord)
        self._attr_unique_id = f"{entry.entry_id}_{clave}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name="MeteoCatoira", manufacturer="MeteoCatoira",
            model="Estación meteorológica de Catoira", configuration_url="https://meteocatoira.es/")
