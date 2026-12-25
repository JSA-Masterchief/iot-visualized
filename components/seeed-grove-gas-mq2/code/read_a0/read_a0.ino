// Print the Grove MQ2 gas sensor's voltage from A0 once a second.
// The wiki's formula: voltage = raw / 1024 * 5.0. The sensor needs a long preheat (wiki: above 24 hours).
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int GAS_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(GAS_PIN);
  float volts = raw / 1024.0 * 5.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts);
  delay(1000);
}
