// PWM a load (LED strip, motor) through a power transistor on pin 9.
// Wiring: see this part's wiring list; motors also need a flyback diode across them.

const int CTRL = 9;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  for (int d = 0; d <= 255; d += 3) { analogWrite(CTRL, d); delay(15); }
  for (int d = 255; d >= 0; d -= 3) { analogWrite(CTRL, d); delay(15); }
}
