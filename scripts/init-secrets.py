#!/usr/bin/env python3
"""Create a private ESPHome secrets file for a new bench. Never replace existing keys."""
import base64
import getpass
import json
import os
from pathlib import Path
import secrets
import sys


def make_secrets(path, ssid, password):
    if not (1 <= len(ssid.encode()) <= 32 and 8 <= len(password.encode()) <= 63):
        raise ValueError("Use a 1–32 byte SSID and an 8–63 byte Wi-Fi passphrase.")
    data = {"wifi_ssid": ssid, "wifi_password": password}
    for key in ("led_api", "room_api"):
        data[key] = base64.b64encode(secrets.token_bytes(32)).decode("ascii")
    text = "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in data.items())
    # Exclusive creation ensures that an existing file or symlink cannot be overwritten.
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600),
                   "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "esphome" / "secrets.yaml"
    if target.exists() or target.is_symlink():
        sys.exit("Existing secrets file left untouched. Keep your original pairing keys.")
    if not sys.stdin.isatty():
        sys.exit("Run this from an interactive terminal to keep the password hidden.")
    ssid = input("2.4 GHz Wi-Fi network name > ")
    pwd = getpass.getpass("Wi-Fi password > ")
    if pwd != getpass.getpass("Repeat password > "):
        sys.exit("Passwords differ. No file written.")
    try:
        make_secrets(target, ssid, pwd)
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
    print("Created esphome/secrets.yaml. Keep it private.")
