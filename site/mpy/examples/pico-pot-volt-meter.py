# Pot volt meter on the Raspberry Pi Pico.
# Pot ends: GND (pin 3) and 3V3 (pin 36). Wiper: GP26 (ADC0, pin 31).
from machine import ADC, Pin
import time

VREF = 3.3                  # the 3V3 rail the pot is wired to
AVERAGE_READS = 16          # the wiper jitters by a count or two

pot = ADC(Pin(26))          # GP26 = ADC0

while True:
    total = 0
    for _ in range(AVERAGE_READS):
        total += pot.read_u16() >> 4        # read_u16() is the 12-bit result scaled to 16 bit; undo that
    raw = total / AVERAGE_READS
    volts = raw * VREF / 4095

    print("raw {:.0f}  volts {:.3f}".format(raw, volts))
    time.sleep_ms(500)
