from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import PERCENTAGE, UnitOfSpeed, UnitOfTemperature, UnitOfPrecipitationDepth
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

T, M = SensorStateClass.MEASUREMENT, None
# clave, nombre, ruta en el JSON, unidad, clase, state_class
SENSORES = [
    ("temp", "Temperatura", ("temp",), UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE, T),
    ("sensacion", "Sensación térmica", ("sensacion",), UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE, T),
    ("hum", "Humedad", ("hum",), PERCENTAGE, SensorDeviceClass.HUMIDITY, T),
    ("viento", "Viento", ("viento_kmh",), UnitOfSpeed.KILOMETERS_PER_HOUR, SensorDeviceClass.WIND_SPEED, T),
    ("racha", "Racha máxima hoy", ("racha_max_hoy",), UnitOfSpeed.KILOMETERS_PER_HOUR, SensorDeviceClass.WIND_SPEED, M),
    ("lluvia_hoy", "Lluvia hoy", ("lluvia_hoy_mm",), UnitOfPrecipitationDepth.MILLIMETERS, SensorDeviceClass.PRECIPITATION, M),
    ("uv", "Índice UV", ("uv",), None, None, T),
    ("max_hoy", "Máxima hoy", ("max_hoy",), UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE, M),
    ("min_hoy", "Mínima hoy", ("min_hoy",), UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE, M),
    ("max_manana", "Máxima mañana", ("manana", "max"), UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE, M),
    ("min_manana", "Mínima mañana", ("manana", "min"), UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE, M),
    ("lluvia_manana", "Lluvia mañana", ("manana", "mm"), UnitOfPrecipitationDepth.MILLIMETERS, SensorDeviceClass.PRECIPITATION, M),
]


async def async_setup_entry(hass, entry, async_add_entities):
    coord = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(Sensor(coord, entry, *s) for s in SENSORES)


class Sensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coord, entry, clave, nombre, ruta, unidad, clase, estado):
        super().__init__(coord)
        self._ruta = ruta
        self._attr_name = nombre
        self._attr_unique_id = f"{entry.entry_id}_{clave}"
        self._attr_native_unit_of_measurement = unidad
        self._attr_device_class = clase
        self._attr_state_class = estado
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name="MeteoCatoira",
            manufacturer="MeteoCatoira", model="Estación de Catoira",
            configuration_url="https://meteocatoira.es/",
        )

    @property
    def native_value(self):
        v = self.coordinator.data
        for k in self._ruta:
            v = v.get(k) if isinstance(v, dict) else None
        return v
