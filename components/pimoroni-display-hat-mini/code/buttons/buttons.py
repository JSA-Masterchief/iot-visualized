# Print each press on the Display HAT Mini's four buttons. The library reads them active low with a pull-up:
# A = GPIO5, B = GPIO6, X = GPIO16, Y = GPIO24. gpiozero's Button uses the same wiring.
from signal import pause
from gpiozero import Button

NAMES = {5: "A", 6: "B", 16: "X", 24: "Y"}
buttons = []
for pin_no, name in NAMES.items():
    button = Button(pin_no)
    button.when_pressed = lambda n=name: print("button", n, "pressed")
    buttons.append(button)

print("Press a button. Ctrl+C to stop.")
pause()
