# Read the three KEY buttons on the 1.3 inch OLED HAT and print each press.
# Wiki pins: KEY1 GPIO21, KEY2 GPIO20, KEY3 GPIO16. The wiki does not say how the buttons are wired; this sketch
# assumes each switch joins its pin to ground, which gpiozero's pull-up input expects. Check the schematic first.
from signal import pause
from gpiozero import Button
from pathlib import Path

print("SPI0 CE0 device:", "present" if Path("/dev/spidev0.0").exists() else "missing (enable SPI in raspi-config)")
NAMES = {21: "KEY1", 20: "KEY2", 16: "KEY3"}
buttons = []
for pin_no, name in NAMES.items():
    button = Button(pin_no)
    button.when_pressed = lambda n=name: print(n, "pressed")
    buttons.append(button)
print("Press a key. Ctrl+C to stop.")
pause()
