XIAO LED-only prototype

The original standalone generator demonstrates the thermostat with the onboard
LED. Leave external outputs and appliances disconnected. It writes an earlier
version of the controller configuration and a room configuration under
~/xiao-lab/esphome. Use a separate account or a scratch HOME directory so this
demo stays separate from an existing controller installation.

Run python3 xiao_demo.py --guide to read its original setup notes.
Run python3 xiao_demo.py interactively for a new LED-only installation.

For the current active-high bench configuration, use ../../docs/setup.md.
Both versions use the same ESPHome device names. Keep only one version of
each node online at a time.
