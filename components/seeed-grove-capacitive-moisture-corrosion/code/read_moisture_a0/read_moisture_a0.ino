// Read the Grove capacitive moisture sensor (corrosion resistant) on A0 and print the raw count.
// The wiki gives no range, so note the count in dry air and in a wet cup, then map between them yourself.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int MOIST_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(MOIST_PIN);
  Serial.print("moisture raw ");
  Serial.println(raw);
  delay(1000);
}
