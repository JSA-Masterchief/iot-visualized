# Read the stepper HAT's control lines without moving a motor. The wiki's table lists these BCM pins.
# The MODE lines are listed as three pins per channel; the wiki does not say which is MODE0, MODE1 or MODE2.
from gpiozero import InputDevice

LINES = {
    "A1A2B1B2 dir": 13, "A1A2B1B2 step": 19, "A1A2B1B2 enable": 12,
    "A1A2B1B2 mode": 16,
    "A3A4B3B4 dir": 24, "A3A4B3B4 step": 18, "A3A4B3B4 enable": 4,
    "A3A4B3B4 mode": 21,
}
for name, bcm in LINES.items():
    print(f"{name:<18} GPIO{bcm:<3} level {int(InputDevice(bcm).value)}")
