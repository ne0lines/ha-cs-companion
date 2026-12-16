"""CS Companion local integration."""
from datetime import timedelta
import hashlib
import hmac
from ipaddress import IPv4Address, IPv4Network
import json
import secrets

from aiohttp import ClientError, ClientTimeout
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
import logging

DOMAIN = "cs_companion"
PLATFORMS = ["sensor", "event"]
EVENTS = ("accept_match", "kill", "double_kill", "triple_kill", "quad_kill",
          "ace", "death", "assist", "mvp", "bomb_planted", "bomb_defused", "bomb_exploded",
          "match_win", "match_loss", "match_draw")


async def fetch(hass, config):
    try:
        host = IPv4Address(config["host"])
        if not any(host in IPv4Network(net) for net in
                   ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.1/32")):
            raise ValueError
        key = bytes.fromhex(config["password"])
        if len(key) != 32:
            raise ValueError
        nonce = secrets.token_hex(16)
        headers = {"X-Nonce": nonce,
                   "X-Signature": hmac.new(key, nonce.encode(), hashlib.sha256).hexdigest()}
        async with async_get_clientsession(hass).get(
            f"http://{host}:17842/cs-companion/", headers=headers,
            timeout=ClientTimeout(total=4), allow_redirects=False
        ) as response:
            response.raise_for_status()
            packet = await response.read()
        return json.loads(AESGCM(key).decrypt(packet[:12], packet[12:], nonce.encode()))
    except (ClientError, TimeoutError, ValueError, InvalidTag) as err:
        raise UpdateFailed("Cannot read CS Companion") from err


async def async_setup_entry(hass, entry):
    async def update():
        return await fetch(hass, entry.data)

    coordinator = DataUpdateCoordinator(
        hass, logging.getLogger(__name__), name=DOMAIN, config_entry=entry,
        update_method=update, update_interval=timedelta(seconds=1)
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
