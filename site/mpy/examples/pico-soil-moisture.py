# Soil moisture on the Pico's ADC0 (GP26). Prints a 0-100 % reading and lights an LED when dry.
# Wiring: probe GND to GND, VCC to 3V3, SIG to GP26. LED anode to GP15 through 220 Ohm, cathode to GND.
# Calibrate: AIR_RAW is the reading in dry air, WATER_RAW the reading in water. The numbers
# below are placeholders; measure your own probe and replace them.
from machine import ADC, Pin
import time

AIR_RAW = 3000              # 0 % (placeholder)
WATER_RAW = 1500            # 100 % (placeholder)
DRY_PERCENT = 30

soil = ADC(Pin(26))         # ADC0
led = Pin(15, Pin.OUT)


def moisture_percent(raw):
    # runs backwards: more water, lower volts
    pct = (raw - AIR_RAW) * 100 // (WATER_RAW - AIR_RAW)
    return max(0, min(100, pct))


while True:
    raw = soil.read_u16() >> 4              # 0..4095
    pct = moisture_percent(raw)

    dry = pct < DRY_PERCENT
    led.value(1 if dry else 0)

    print("raw", raw, " moisture", pct, "%", " DRY" if dry else "")
    time.sleep(1)
