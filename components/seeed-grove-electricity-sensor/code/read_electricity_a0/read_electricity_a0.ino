// Read the Grove electricity sensor (AC current transformer) on A0 and print the raw value.
// The wiki: transformation ratio 2000:1, input 0 to 5 A. This sketch prints the raw value only; calibrate it
// against a known load before you convert it to amps.
// Wiring: SIG -> A0, GND -> GND. The module has no VCC pin.
const int CT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(CT_PIN);
  Serial.print("raw ");
  Serial.println(raw);
  delay(500);
}
