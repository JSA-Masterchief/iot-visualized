// LM4040 (2.5 V grade) as a stable reference: read the cathode voltage on A0.
// Wiring: CATHODE (pin 2) -> A0, ANODE (pin 3) -> GND. Add a 1 kOhm resistor from 5V to the CATHODE (pin 2)
// so the reference has a current to run on. Without that resistor the cathode floats.
// The Uno's reading should be close to 2.5 V (the reference voltage) plus the Uno's own error.

const int REF_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(REF_PIN);
  Serial.print("reference V = ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(500);
}
