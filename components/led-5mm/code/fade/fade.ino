// Fade an LED up and down with PWM on pin 9.
// Wiring: pin 9 -> 220 Ohm resistor -> LED anode (long leg); LED cathode -> GND

const int LED = 9;          // a PWM pin (marked ~ on the Uno)

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  for (int b = 0; b <= 255; b++) { analogWrite(LED, b); delay(4); }
  for (int b = 255; b >= 0; b--) { analogWrite(LED, b); delay(4); }
}
