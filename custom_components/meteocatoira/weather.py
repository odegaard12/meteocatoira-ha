from datetime import timedelta

from homeassistant.components.weather import Forecast, WeatherEntity, WeatherEntityFeature
from homeassistant.const import UnitOfPrecipitationDepth, UnitOfSpeed, UnitOfTemperature
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .entidad import Base
from .logica import condicion, condicion_manana, valor


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Tiempo(hass.data[DOMAIN][entry.entry_id], entry)])


class Tiempo(Base, WeatherEntity):
    """La tarjeta de tiempo de siempre de Home Assistant, con la estación de Catoira."""
    _attr_name = None   # toma el nombre del dispositivo: «MeteoCatoira»
    _attr_attribution = "Fuente de los datos: MeteoCatoira y Xunta de Galicia, Consellería de Medio Ambiente e Cambio Climático (MeteoGalicia). Previsión VIKINGO: CC BY-SA 4.0"
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_native_wind_speed_unit = UnitOfSpeed.KILOMETERS_PER_HOUR
    _attr_native_precipitation_unit = UnitOfPrecipitationDepth.MILLIMETERS
    _attr_supported_features = WeatherEntityFeature.FORECAST_DAILY

    def __init__(self, coord, entry):
        super().__init__(coord, entry, "tiempo")

    def _v(self, *ruta):
        return valor(self.coordinator.data, ruta)

    @property
    def available(self):
        return super().available and self.coordinator.en_directo()

    @property
    def condition(self):
        d = self.coordinator.data
        return condicion(d.get("cielo"), bool(d.get("noche")))

    @property
    def native_temperature(self):
        return self._v("temp")

    @property
    def native_apparent_temperature(self):
        return self._v("sensacion")

    @property
    def humidity(self):
        return self._v("hum")

    @property
    def native_wind_speed(self):
        return self._v("viento_kmh")

    @property
    def native_wind_gust_speed(self):
        return self._v("racha_kmh")

    @property
    def wind_bearing(self):
        return self._v("viento_deg")

    @property
    def uv_index(self):
        return self._v("uv")

    async def async_forecast_daily(self):
        """Solo mañana: es lo que la estación publica (cielo, máxima, mínima y lluvia)."""
        m = (self.coordinator.data or {}).get("manana") or {}
        if valor(m, ("max",)) is None and valor(m, ("min",)) is None:
            return None
        manana = (dt_util.now() + timedelta(days=1)).replace(hour=12, minute=0, second=0, microsecond=0)
        return [Forecast(datetime=manana.isoformat(), condition=condicion_manana(m.get("cielo")),
                         native_temperature=valor(m, ("max",)),
                         native_templow=valor(m, ("min",)), native_precipitation=valor(m, ("mm",)),
                         precipitation_probability=valor(m, ("lluvia_pct",)))]
