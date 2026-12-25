// Read a 15 V zener through a divider on A0. The divider keeps A0 below 5 V.
// Wiring: 24 V supply (not the Uno) -> 1 kOhm -> zener cathode (band end); zener anode -> GND.
// Divider: zener cathode -> 10 kOhm -> A0 -> 30 kOhm -> GND. A0 sees one quarter of the zener voltage.

const float DIVIDER = 4.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0 * DIVIDER;
  Serial.print("zener: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
