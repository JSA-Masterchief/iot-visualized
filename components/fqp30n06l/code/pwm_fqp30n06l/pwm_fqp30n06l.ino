// PWM a load through a logic-level MOSFET on pin D9.
// Wiring: gate through 220 Ohm to D9 (see this part's wiring list); source to GND.
// Put a flyback diode across any motor or solenoid.

const int CTRL = 9;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  for (int d = 0; d <= 255; d += 3) {
    analogWrite(CTRL, d);
    delay(15);
  }
  for (int d = 255; d >= 0; d -= 3) {
    analogWrite(CTRL, d);
    delay(15);
  }
}
