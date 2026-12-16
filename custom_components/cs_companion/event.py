from homeassistant.components.event import EventEntity
from homeassistant.core import callback

from . import EVENTS
from .entity import CompanionEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([MatchEvent(entry)])


class MatchEvent(CompanionEntity, EventEntity):
    _attr_event_types = list(EVENTS)

    def __init__(self, entry):
        super().__init__(entry, "match_event")
        self.entry_id = entry.entry_id
        self.host = entry.data["host"]
        self.session = self.coordinator.data["session"]
        self.cursor = self.coordinator.data["sequence"]

    @callback
    def _handle_coordinator_update(self):
        data = self.coordinator.data
        if not self.coordinator.last_update_success:
            self.session = None
        else:
            if self.session == data["session"]:
                for event in data["events"]:
                    name = event["name"]
                    if event["id"] > self.cursor and name in EVENTS:
                        self._trigger_event(name)
                        self.hass.bus.async_fire("cs_companion_event", {
                            "type": name, "entry_id": self.entry_id,
                            "host": self.host,
                        })
                        self.async_write_ha_state()
            self.session = data["session"]
            self.cursor = data["sequence"]
        super()._handle_coordinator_update()
