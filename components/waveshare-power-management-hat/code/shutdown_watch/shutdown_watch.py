# Tell the Raspberry Pi that it is running, and watch for a shutdown request from the HAT.
# The wiki's table: GPIO21 is set high after boot and low after shutdown; the HAT raises GPIO20 to ask the Pi
# to shut down. This script only sets GPIO21 and reports GPIO20. It does not run a shutdown command.
import time
from gpiozero import DigitalOutputDevice, InputDevice

running = DigitalOutputDevice(21, initial_value=True)
request = InputDevice(20)
print("GPIO21 set high: the Pi is running")
try:
    while True:
        print("shutdown request (GPIO20):", "HIGH" if request.value else "low")
        time.sleep(2)
except KeyboardInterrupt:
    running.off()
    print("GPIO21 set low")
