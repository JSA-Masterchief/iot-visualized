// PWM a DC motor through the transistor on pin 9, ramping the speed up and down.
// Wiring: see this part's wiring list; the motor needs a flyback diode across it.

const int CTRL = 9;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  for (int d = 0; d <= 255; d += 3) { analogWrite(CTRL, d); delay(15); }
  for (int d = 255; d >= 0; d -= 3) { analogWrite(CTRL, d); delay(15); }
}
