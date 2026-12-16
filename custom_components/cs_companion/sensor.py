from homeassistant.components.sensor import SensorEntity

from .entity import CompanionEntity

KEYS = ("map", "team", "round", "phase", "round_phase", "ct_score", "t_score",
        "kills", "deaths", "assists", "mvps", "round_kills", "health", "armor", "money")


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(CompanionSensor(entry, key) for key in KEYS)


class CompanionSensor(CompanionEntity, SensorEntity):
    @property
    def native_value(self):
        return (self.coordinator.data["state"] or {}).get(self.key)
