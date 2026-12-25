# Show the state of the two CAN FD interfaces that the 2-CH CAN FD HAT creates with its device-tree overlays.
# The wiki's A-mode lines: dtoverlay=mcp251xfd,spi0-0,interrupt=25 and dtoverlay=mcp251xfd,spi1-0,interrupt=24.
# The interfaces appear as can0 and can1 (the usual naming). This only reads the kernel's status files; no frames are sent.
from pathlib import Path

for name in ("can0", "can1"):
    state = Path("/sys/class/net") / name / "operstate"
    if state.exists():
        print(name, "state:", state.read_text().strip())
    else:
        print(name, "is missing: check the dtoverlay lines in config.txt and reboot")
