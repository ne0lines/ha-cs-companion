"""Pair with a desktop."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from homeassistant.helpers.update_coordinator import UpdateFailed

from . import DOMAIN, fetch
from .pairing import parse_code


class CompanionFlow(config_entries.ConfigFlow, domain=DOMAIN):
    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                config = parse_code(user_input["password"])
                await fetch(self.hass, config)
            except ValueError:
                errors["base"] = "invalid_code"
            except UpdateFailed:
                errors["base"] = "cannot_connect"
            else:
                host = config["host"]
                await self.async_set_unique_id(host)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=f"CS Companion {host}", data=config)
        return self.async_show_form(
            step_id="user", errors=errors,
            data_schema=vol.Schema({
                vol.Required("password"): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                ),
            }),
        )
