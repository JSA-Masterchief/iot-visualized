// D2F wiring: COM -> GND, NO -> D2 (NC not wired).
// INPUT_PULLUP keeps D2 high until the plunger closes the contact to ground.

const int BUTTON = 2;
const int LED = 13;

void setup() {
  pinMode(BUTTON, INPUT_PULLUP);
  pinMode(LED, OUTPUT);
}

void loop() {
  bool pressed = (digitalRead(BUTTON) == LOW);
  digitalWrite(LED, pressed ? HIGH : LOW);
}
