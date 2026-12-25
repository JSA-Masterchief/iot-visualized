# Print a line for each key and joystick direction on the 1.44 inch LCD HAT.
# Pins from the wiki table: KEY1 GPIO21, KEY2 GPIO20, KEY3 GPIO16, UP GPIO6, DOWN GPIO19, LEFT GPIO5,
# RIGHT GPIO26, PRESS GPIO13. The wiki does not say how the switches are wired. This sketch assumes each
# switch joins its pin to ground, which gpiozero's pull-up input expects. Check the schematic before relying on it.
from signal import pause
from gpiozero import Button

NAMES = {21: "KEY1", 20: "KEY2", 16: "KEY3", 6: "UP", 19: "DOWN", 5: "LEFT", 26: "RIGHT", 13: "PRESS"}
buttons = []
for pin_no, name in NAMES.items():
    button = Button(pin_no)
    button.when_pressed = lambda n=name: print(n, "pressed")
    buttons.append(button)

print("Press a key or move the joystick. Ctrl+C to stop.")
pause()
