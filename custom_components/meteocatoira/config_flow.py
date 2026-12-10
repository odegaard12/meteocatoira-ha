import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DEFAULT_URL, DOMAIN, INTERVALO_SEG, MAX_EDAD_MIN


class MeteoCatoiraFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    def async_get_options_flow(entry):
        return Opciones()

    async def async_step_user(self, user_input=None):
        errores = {}
        if user_input is not None:
            url = user_input["url"].strip()
            try:
                async with async_get_clientsession(self.hass).get(url, timeout=20) as r:
                    r.raise_for_status()
                    datos = await r.json(content_type=None)
                if not isinstance(datos, dict) or "temp" not in datos:
                    raise ValueError
            except Exception:
                errores["base"] = "no_conecta"
            else:
                await self.async_set_unique_id(url)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title="MeteoCatoira", data={"url": url})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required("url", default=DEFAULT_URL): str}),
            errors=errores,
        )


class Opciones(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        o = self.config_entry.options
        return self.async_show_form(step_id="init", data_schema=vol.Schema({
            vol.Required("intervalo", default=o.get("intervalo", INTERVALO_SEG)): vol.All(int, vol.Range(min=60, max=3600)),
            vol.Required("max_edad_min", default=o.get("max_edad_min", MAX_EDAD_MIN)): vol.All(int, vol.Range(min=5, max=720)),
        }))
