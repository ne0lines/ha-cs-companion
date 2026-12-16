"""Decode a pairing code without exposing its contents in errors."""
import base64
from ipaddress import IPv4Address
import re


def parse_code(code: str) -> dict[str, str]:
    code = code.strip()
    if not re.fullmatch(r"CS1-[A-Za-z0-9_-]{48}", code):
        raise ValueError("Invalid pairing code")
    raw = base64.urlsafe_b64decode(code[4:])
    return {"host": str(IPv4Address(raw[:4])), "password": raw[4:].hex()}
