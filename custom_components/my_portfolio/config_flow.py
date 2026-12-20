"""Singleton local portfolio setup; credentials are never saved in config entries."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback

from .const import DOMAIN
from .revolut_sync import normalized_options


class MyPortfolioConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="My Portfolio", data={})
        return self.async_show_form(step_id="user")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return MyPortfolioOptionsFlow()


class MyPortfolioOptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                options = normalized_options(user_input)
            except ValueError:
                errors["base"] = "invalid_settings"
            else:
                return self.async_create_entry(title="", data=options)
        defaults = normalized_options(self.config_entry.options)
        schema = vol.Schema({
            vol.Required("revx_enabled", default=defaults["revx_enabled"]): bool,
            vol.Required("revx_poll_minutes", default=defaults["revx_poll_minutes"]): vol.All(int, vol.Range(min=15, max=120)),
            vol.Required("revx_history_days", default=defaults["revx_history_days"]): vol.All(int, vol.Range(min=1, max=31)),
        })
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
