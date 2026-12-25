# Print presses on the four playback buttons and drive the DAC enable line high.
# The product page: buttons are active low on BCM 5, 6, 16 and 24; the DAC enable line is BCM 25 and must be high.
from signal import pause
from gpiozero import Button, DigitalOutputDevice

dac_enable = DigitalOutputDevice(25, initial_value=True)
NAMES = {5: "button 1", 6: "button 2", 16: "button 3", 24: "button 4"}
buttons = []
for pin_no, name in NAMES.items():
    button = Button(pin_no)
    button.when_pressed = lambda n=name: print(n, "pressed")
    buttons.append(button)

print("DAC enable (GPIO25) is high. Press a button. Ctrl+C to stop.")
pause()
