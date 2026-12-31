# Switch each relay in turn
# Uses gpiozero (preinstalled on Raspberry Pi OS). The BCM pins are the ones in the wiki's table.
from gpiozero import OutputDevice
from time import sleep

PINS = [26, 20, 21]
relays = [OutputDevice(p, active_high=False, initial_value=False) for p in PINS]
for i, r in enumerate(relays, 1):
    r.on()
    print('channel', i, 'on')
    sleep(0.5)
    r.off()
    print('channel', i, 'off')
