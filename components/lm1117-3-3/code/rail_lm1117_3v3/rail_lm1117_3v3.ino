// LM1117-3.3: read the 3.3 V output on A0 through a divider (two 10 kOhm resistors), so the Uno sees about 1.65 V.
// Wiring: VIN (pin 3) -> 5V, GND (pin 1) -> GND, VOUT (pin 2) -> 10 kOhm -> A0, and A0 -> 10 kOhm -> GND.
// The sketch doubles the reading to get the rail voltage back.

const int SENSE_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(SENSE_PIN);
  float rail = raw * 5.0 / 1023.0 * 2.0;   // divider halves the voltage
  Serial.print("3.3 V rail = ");
  Serial.print(rail, 2);
  Serial.println(" V");
  delay(500);
}
