// SparkFun TEMT6000 ambient light sensor: read how bright it is, no library.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0.
// SIG is a voltage divider with the phototransistor: more light means a higher voltage.

const int SIG = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(SIG);      // 0 to 1023
  Serial.print("light: ");
  Serial.print(raw);
  Serial.print("  (");
  Serial.print(raw * 5.0 / 1023.0, 2);
  Serial.println(" V)");
  delay(300);
}
