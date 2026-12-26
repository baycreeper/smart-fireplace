#!/usr/bin/env bash
# Use with the gas appliance physically isolated from the relay. Test unloaded.
(
  set -e
  cd ~/xiao-lab/esphome
  sudo python3 - <<'PY'
from pathlib import Path
import shutil, time
p = Path("xiao-led-demo.yaml")
s = p.read_text()
a = "id: demo_led_gpio\n    internal: true\n    pin:\n      number: GPIO1\n      inverted: "
b = "\n    restore_mode: ALWAYS_OFF"
if s.count(a) != 1 or not any(a+x+b in s for x in ("true", "false")):
    raise SystemExit("Unexpected GPIO1 config. Stopped before upload.")
if a+"true"+b in s:
    print("Backup", shutil.copy2(p, f"{p}.{time.time_ns()}.bak"))
    p.write_text(s.replace(a+"true"+b, a+"false"+b))
print("GPIO1 active HIGH")
PY
  cd ..
  sudo docker compose exec -T esphome esphome run /config/xiao-led-demo.yaml --device "${RELAY_IP:-OTA}" --no-logs
)
