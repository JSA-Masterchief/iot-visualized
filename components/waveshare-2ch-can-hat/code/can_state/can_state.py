# Check the two CAN interfaces that the 2-CH CAN HAT creates. The wiki's config.txt adds
# dtoverlay=mcp2515-can1,... (interrupt 25) and dtoverlay=mcp2515-can0,... (interrupt 23), and the
# interfaces then show up as can0 and can1. This only reads the kernel's status files; no library is used.
from pathlib import Path

for name in ("can0", "can1"):
    state = Path("/sys/class/net") / name / "operstate"
    if state.exists():
        print(name, "state:", state.read_text().strip())
    else:
        print(name, "is missing: check the dtoverlay lines in config.txt and reboot")
