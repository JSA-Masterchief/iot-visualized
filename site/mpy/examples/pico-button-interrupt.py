# A button on GP14 counts presses with an interrupt. Each press toggles the LED on GP15.
# Wiring: button leg 1a to GP14, leg 2b to GND. LED anode to GP15 through 220 Ohm, cathode to GND.
# GP14 uses the internal pull-up, so the pin reads 1 until the button pulls it to 0.
from machine import Pin
import time

BUTTON_PIN = 14
LED_PIN = 15
DEBOUNCE_MS = 30            # ignore contact bounce for this long after a press

button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)
led = Pin(LED_PIN, Pin.OUT)

presses = 0
last_press = 0


def on_press(pin):          # runs when GP14 falls from 1 to 0 (keep it short: no print here)
    global presses, last_press
    now = time.ticks_ms()
    if time.ticks_diff(now, last_press) > DEBOUNCE_MS:
        presses += 1
        last_press = now


button.irq(trigger=Pin.IRQ_FALLING, handler=on_press)

print("Ready: press the button")
shown = 0
while True:
    n = presses
    if n != shown:
        shown = n
        on = (n % 2) == 1
        led.value(1 if on else 0)
        print("press", n, "  LED on" if on else "  LED off")
    time.sleep_ms(5)
