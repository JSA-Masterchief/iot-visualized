// ATtiny85: fade an LED on PB0 (physical pin 5).
// Wiring: VCC -> 5V, GND -> GND, PB0 -> 1 kOhm -> LED -> GND
// Compile with ATTinyCore (board: ATtiny25/45/85).

const int LED = 0;              // PB0, a PWM pin

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  for (int b = 0; b < 256; b++) { analogWrite(LED, b); delay(4); }
  for (int b = 255; b >= 0; b--) { analogWrite(LED, b); delay(4); }
}
