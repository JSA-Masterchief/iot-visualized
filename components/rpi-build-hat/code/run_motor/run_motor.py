# Run motor A on port A of the Raspberry Pi Build HAT for two seconds at a low speed.
# The motor needs the 8 V supply on the barrel jack; the Pi alone cannot drive it. The library talks to the
# HAT's microcontroller over GPIO14 (TX) and GPIO15 (RX), so do not use those pins for anything else.
from buildhat import Motor

motor_a = Motor("A")
motor_a.run_for_seconds(2, speed=20)
print("motor A ran for 2 seconds")
