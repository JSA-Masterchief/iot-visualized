// Touch lamp: each new touch on the pad toggles the LED. Holding still does not toggle again.
// Wiring: touch SIG -> D2, VCC -> 5V, GND -> GND_1; LED anode -> 220 Ohm -> D9, cathode -> GND_2

const int TOUCH = 2;
const int LAMP = 9;
bool lampOn = false;
int lastState = LOW;

void setup() {
  pinMode(TOUCH, INPUT);
  pinMode(LAMP, OUTPUT);
}

void loop() {
  int state = digitalRead(TOUCH);
  if (state == HIGH && lastState == LOW) {   // a new touch starts
    lampOn = !lampOn;
    digitalWrite(LAMP, lampOn);
    delay(250);                              // ignore the rest of this touch
  }
  lastState = state;
}
