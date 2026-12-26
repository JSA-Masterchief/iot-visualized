# INA219 power meter on the Pico's I2C0 bus (SDA GP4, SCL GP5).
# The meter sits between 3V3 and the load: VIN+ on the supply side, VIN- on the load side.
# Wiring: VIN and VIN+ to 3V3, GND to GND, SCL to GP5, SDA to GP4.
from machine import I2C, Pin
import time

ADDR = 0x40
REG_CONFIG, REG_BUS, REG_POWER, REG_CURRENT, REG_CALIBRATION = 0x00, 0x02, 0x03, 0x04, 0x05

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=100000)

if ADDR not in i2c.scan():
    raise OSError("No INA219 found. Check GP4 (SDA), GP5 (SCL), 3V3 and GND.")


def write16(reg, value):
    i2c.writeto_mem(ADDR, reg, bytes([value >> 8, value & 0xFF]))


def read16(reg):
    d = i2c.readfrom_mem(ADDR, reg, 2)
    return (d[0] << 8) | d[1]


def signed(v):
    return v - 65536 if v & 0x8000 else v


# 16 V bus range, 40 mV shunt range, 12-bit ADCs, continuous shunt + bus (the same settings as
# Adafruit's setCalibration_16V_400mA). With a 0.1 Ohm shunt: 50 uA per current count, 1 mW per power count.
write16(REG_CALIBRATION, 8192)
write16(REG_CONFIG, 0x041F)
CURRENT_DIVIDER_MA = 20     # counts per mA
POWER_MULTIPLIER_MW = 1     # mW per count

while True:
    bus_v = (read16(REG_BUS) >> 3) * 0.004             # 4 mV per count, bits 15:3
    ma = signed(read16(REG_CURRENT)) / CURRENT_DIVIDER_MA
    mw = read16(REG_POWER) * POWER_MULTIPLIER_MW

    print("bus {:.2f} V   current {:.1f} mA   power {:.1f} mW".format(bus_v, ma, mw))
    time.sleep_ms(500)
