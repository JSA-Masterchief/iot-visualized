# Raspberry Pi Zero 2 W: blink an LED on GPIO17 (header pin 11) with gpiozero.
# Wiring: pin 11 (GPIO17) -> 330 Ohm -> LED anode; LED cathode -> pin 9 (GND)
# Run with: python3 blink.py

from signal import pause
from gpiozero import LED

led = LED(17)
led.blink(on_time=0.5, off_time=0.5)
pause()
