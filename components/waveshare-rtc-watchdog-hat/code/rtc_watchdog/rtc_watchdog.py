# Read the RTC time once and feed the watchdog once. The wiki's commands: `sudo hwclock -r` reads the RTC, and the
# watchdog is fed when the D4 pin (GPIO4) toggles. The sketch toggles GPIO4 a few times and then leaves it low.
import subprocess
from time import sleep
from gpiozero import DigitalOutputDevice

result = subprocess.run(["sudo", "hwclock", "-r"], capture_output=True, text=True)
print("RTC:", result.stdout.strip() or result.stderr.strip())

feed = DigitalOutputDevice(4)
for _ in range(4):
    feed.toggle()
    sleep(0.5)
feed.off()
print("GPIO4 toggled 4 times (watchdog fed)")
