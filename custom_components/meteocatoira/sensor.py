from datetime import datetime, timedelta, timezone

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import (PERCENTAGE, EntityCategory, UnitOfPrecipitationDepth, UnitOfSpeed,
                                 UnitOfTemperature, UnitOfVolumetricFlux)

from .const import DOMAIN
from .entidad import Base
from .logica import valor

MED, TOT = SensorStateClass.MEASUREMENT, SensorStateClass.TOTAL_INCREASING
C, KMH, MM = UnitOfTemperature.CELSIUS, UnitOfSpeed.KILOMETERS_PER_HOUR, UnitOfPrecipitationDepth.MILLIMETERS
T, V, P = SensorDeviceClass.TEMPERATURE, SensorDeviceClass.WIND_SPEED, SensorDeviceClass.PRECIPITATION

# clave, nombre, ruta en el JSON, unidad, clase, state_class, viva
# viva = lectura de la estación: si deja de llegar, la entidad pasa a «no disponible».
# Las previsiones (mañana, VIKINGO) se mantienen: no dependen de la estación.
SENSORES = [
    ("temp", "Temperatura", ("temp",), C, T, MED, True),
    ("sensacion", "Sensación térmica", ("sensacion",), C, T, MED, True),
    ("hum", "Humedad", ("hum",), PERCENTAGE, SensorDeviceClass.HUMIDITY, MED, True),
    ("viento", "Viento", ("viento_kmh",), KMH, V, MED, True),
    ("viento_dir", "Dirección del viento", ("viento_dir",), None, None, None, True),
    ("racha_kmh", "Racha", ("racha_kmh",), KMH, V, MED, True),
    ("racha", "Racha máxima hoy", ("racha_max_hoy",), KMH, V, None, True),
    ("lluvia_ahora", "Intensidad de lluvia", ("lluvia_ahora_mmh",), UnitOfVolumetricFlux.MILLIMETERS_PER_HOUR,
     SensorDeviceClass.PRECIPITATION_INTENSITY, MED, True),
    ("lluvia_hoy", "Lluvia hoy", ("lluvia_hoy_mm",), MM, P, TOT, True),
    ("uv", "Índice UV", ("uv",), None, None, MED, True),
    ("tendencia", "Tendencia en 1 hora", ("tendencia_1h",), C, None, MED, True),
    ("max_hoy", "Máxima medida hoy", ("max_hoy",), C, T, None, True),
    ("min_hoy", "Mínima medida hoy", ("min_hoy",), C, T, None, True),
    ("max_manana", "Máxima mañana", ("manana", "max"), C, T, None, False),
    ("min_manana", "Mínima mañana", ("manana", "min"), C, T, None, False),
    ("lluvia_manana", "Lluvia mañana", ("manana", "mm"), MM, P, None, False),
    ("lluvia_pct_manana", "Probabilidad de lluvia mañana", ("manana", "lluvia_pct"), PERCENTAGE, None, None, False),
    ("vikingo_max", "VIKINGO máxima prevista", ("vikingo", "max"), C, T, None, False),
    ("vikingo_min", "VIKINGO mínima prevista", ("vikingo", "min"), C, T, None, False),
    ("vikingo_pop", "VIKINGO probabilidad de lluvia prevista", ("vikingo", "pop"), PERCENTAGE, None, None, False),
]


async def async_setup_entry(hass, entry, async_add_entities):
    coord = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([Sensor(coord, entry, *s) for s in SENSORES] + [UltimaLectura(coord, entry)])


class Sensor(Base, SensorEntity):
    def __init__(self, coord, entry, clave, nombre, ruta, unidad, clase, estado, viva):
        super().__init__(coord, entry, clave)
        self._ruta, self._viva = ruta, viva
        self._attr_name = nombre
        self._attr_native_unit_of_measurement = unidad
        self._attr_device_class = clase
        self._attr_state_class = estado
        if unidad in (C, KMH, MM):
            self._attr_suggested_display_precision = 1

    @property
    def available(self):
        return super().available and (not self._viva or self.coordinator.en_directo())

    @property
    def native_value(self):
        return valor(self.coordinator.data, self._ruta)

    @property
    def extra_state_attributes(self):
        # VIKINGO es de «hoy» hasta las 17:30 y de «mañana» después: se dice en un atributo
        if self._ruta[0] == "vikingo":
            return {"dia": valor(self.coordinator.data, ("vikingo", "dia"))}
        return None


class UltimaLectura(Base, SensorEntity):
    """Cuándo midió la estación por última vez. Sigue disponible aunque la estación calle: así se ve desde cuándo."""
    _attr_name = "Última lectura"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coord, entry):
        super().__init__(coord, entry, "ultima_lectura")

    @property
    def native_value(self):
        edad = self.coordinator.edad()
        if edad is None:
            return None
        return datetime.now(timezone.utc).replace(microsecond=0) - timedelta(seconds=edad)
