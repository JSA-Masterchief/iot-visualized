// Fade a load through the Grove MOSFET on D6 with PWM, from off to full and back.
// D6 is a PWM pin on the Uno. Vin and Vout are wired to the load and its own supply, not to the Uno.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D6 (NC not used).

const int GATE_PIN = 6;

void setup() {
  pinMode(GATE_PIN, OUTPUT);
}

void loop() {
  for (int duty = 0; duty <= 255; duty += 5) {
    analogWrite(GATE_PIN, duty);
    delay(30);
  }
  for (int duty = 255; duty >= 0; duty -= 5) {
    analogWrite(GATE_PIN, duty);
    delay(30);
  }
}
