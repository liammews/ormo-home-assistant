"""Set up Ormo from Settings → Devices & services."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_API_KEY
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import OrmoAuthError, OrmoClient, OrmoError, Workspace
from .const import CONF_URL, DEFAULT_URL, DOMAIN

_LOGGER = logging.getLogger(__name__)

KEY_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


class OrmoConfigFlow(ConfigFlow, domain=DOMAIN):
    """Asks for the Ormo address and an API key."""

    VERSION = 1

    async def _check(self, url: str, api_key: str) -> tuple[Workspace | None, dict[str, str]]:
        client = OrmoClient(async_get_clientsession(self.hass), url, api_key)
        try:
            return await client.workspace(), {}
        except OrmoAuthError:
            return None, {"base": "invalid_auth"}
        except OrmoError:
            return None, {"base": "cannot_connect"}
        except Exception:
            _LOGGER.exception("Unexpected error checking Ormo")
            return None, {"base": "unknown"}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            url = user_input[CONF_URL].strip().rstrip("/")
            if not url.startswith(("https://", "http://")):
                url = f"https://{url}"
            workspace, errors = await self._check(url, user_input[CONF_API_KEY].strip())
            if workspace:
                await self.async_set_unique_id(workspace.id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=workspace.name,
                    data={CONF_URL: url, CONF_API_KEY: user_input[CONF_API_KEY].strip()},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required(CONF_URL): str,
                        vol.Required(CONF_API_KEY): KEY_SELECTOR,
                    }
                ),
                user_input or {CONF_URL: DEFAULT_URL},
            ),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        entry = self._get_reauth_entry()
        if user_input is not None:
            workspace, errors = await self._check(entry.data[CONF_URL], user_input[CONF_API_KEY].strip())
            if workspace:
                await self.async_set_unique_id(workspace.id)
                self._abort_if_unique_id_mismatch(reason="wrong_workspace")
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_API_KEY: user_input[CONF_API_KEY].strip()}
                )

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_API_KEY): KEY_SELECTOR}),
            description_placeholders={"url": entry.data[CONF_URL]},
            errors=errors,
        )
