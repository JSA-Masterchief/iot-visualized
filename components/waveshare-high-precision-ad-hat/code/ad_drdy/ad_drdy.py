# Pulse RESET (BCM18) and print the DRDY line (BCM17) of the High-Precision AD HAT. Uses gpiozero.
from gpiozero import DigitalOutputDevice, DigitalInputDevice
from time import sleep

reset = DigitalOutputDevice(18, initial_value=True)
drdy = DigitalInputDevice(17)
reset.off()
sleep(0.2)
reset.on()
sleep(0.5)
print('DRDY (low = data ready):', drdy.value)
