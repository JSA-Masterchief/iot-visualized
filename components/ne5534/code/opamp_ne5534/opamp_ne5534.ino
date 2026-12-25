// NE5534: the op amp needs a positive and a negative supply (not on the Arduino). This sketch only reads
// the output node through a voltage divider that you build: the divider must keep the node below 5 V.
// Suggested: output (pin 6) -> 10 kOhm -> A0, A0 -> 10 kOhm -> GND. A0 reads half the output voltage.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  float volts = raw * 5.0 / 1023.0 * 2.0;   // undo the divider
  Serial.print("op amp output ~ ");
  Serial.print(volts, 2);
  Serial.println(" V");
  delay(500);
}
