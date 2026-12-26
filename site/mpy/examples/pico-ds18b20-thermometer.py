# DS18B20 thermometer on GP2. Prints Celsius and Fahrenheit once a second.
# Wiring: VDD to 3V3, DQ to GP2, GND to GND. Needs a 4.7 kOhm pull-up between DQ and 3V3.
from machine import Pin
import onewire
import ds18x20
import time

bus = onewire.OneWire(Pin(2))               # GP2
sensor = ds18x20.DS18X20(bus)

roms = sensor.scan()
print("Sensors found:", len(roms))

while True:
    if not roms:
        print("No reading: check DQ, the pull-up resistor and GND")
        time.sleep(1)
        roms = sensor.scan()
        continue

    sensor.convert_temp()                   # starts the conversion, up to 750 ms at 12 bit
    time.sleep_ms(750)
    c = sensor.read_temp(roms[0])
    print("Temp: {:.2f} C  {:.2f} F".format(c, c * 9 / 5 + 32))
    time.sleep_ms(250)
