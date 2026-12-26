# MPU-6050 tilt on the Pico's I2C0 bus (SDA GP4, SCL GP5). Roll and pitch come from gravity.
# Wiring: VIN to 3V3, GND to GND, SCL to GP5, SDA to GP4.
from machine import I2C, Pin
import math
import time

ADDR = 0x68                 # AD0 low
PWR_MGMT_1 = 0x6B           # register map: MPU-6000/6050 Register Map, section 4.28
ACCEL_XOUT_H = 0x3B         # accel X,Y,Z, temperature, gyro X,Y,Z: 14 bytes, high byte first

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=100000)

if ADDR not in i2c.scan():
    raise OSError("No MPU-6050 found. Check GP4 (SDA), GP5 (SCL), 3V3 and GND.")

i2c.writeto_mem(ADDR, PWR_MGMT_1, b"\x00")   # wake it up: it starts in sleep mode
time.sleep_ms(100)


def s16(buf, i):
    v = (buf[i] << 8) | buf[i + 1]
    return v - 65536 if v & 0x8000 else v


while True:
    d = i2c.readfrom_mem(ADDR, ACCEL_XOUT_H, 14)
    g = 9.80665 / 16384     # +-2 g range: 16384 counts per g
    ax, ay, az = s16(d, 0) * g, s16(d, 2) * g, s16(d, 4) * g
    gyro_z = s16(d, 12) / 131 * math.pi / 180    # 131 counts per degree/s at +-250 deg/s

    # Angles of the board relative to flat, found from the direction of gravity.
    roll = math.atan2(ay, az) * 180 / math.pi
    pitch = math.atan2(-ax, math.sqrt(ay * ay + az * az)) * 180 / math.pi

    print("roll {:.1f}  pitch {:.1f}  gyro z {:.2f}".format(roll, pitch, gyro_z))
    time.sleep_ms(100)
