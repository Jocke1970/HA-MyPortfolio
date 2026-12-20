"""Local manual balance refresh; never sends a broker mutation."""
from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([RevolutRefreshButton(entry)])


class RevolutRefreshButton(ButtonEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "revolut_x_refresh"
    _attr_icon = "mdi:refresh"

    def __init__(self, entry):
        self._entry = entry
        self._attr_unique_id = entry.entry_id + "_revx_refresh"

    @property
    def available(self):
        runtime = self._entry.runtime_data
        return runtime is not None and runtime.revx.enabled

    async def async_press(self):
        if not await self._entry.runtime_data.manual_refresh():
            raise HomeAssistantError("Revolut X refresh unavailable or minimum one-hour interval not elapsed")
