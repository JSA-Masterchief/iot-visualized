# PWM LED fade on the Raspberry Pi Pico.
# The LED is on GP15 (pin 20) through 220 Ohm. duty_u16() sets the PWM duty
# cycle from 0 (off) to 65535 (full on).
from machine import Pin, PWM
import time

PWM_MAX = 255               # we count 0..255 like the C++ version, then scale to 16 bit
STEP_DELAY_MS = 5           # time per step; change it to change the speed

led = PWM(Pin(15))
led.freq(1000)              # 1 kHz is far above what the eye can follow
led.duty_u16(0)


def set_duty(duty):
    led.duty_u16(duty * 65535 // PWM_MAX)


while True:
    print("UP")
    for duty in range(0, PWM_MAX + 1):
        set_duty(duty)
        time.sleep_ms(STEP_DELAY_MS)

    print("DOWN")
    for duty in range(PWM_MAX, -1, -1):
        set_duty(duty)
        time.sleep_ms(STEP_DELAY_MS)
