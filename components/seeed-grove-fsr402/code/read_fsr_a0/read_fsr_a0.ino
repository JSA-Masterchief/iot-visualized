// Read the Grove round force sensor (FSR402) on A0 and print the raw count and the voltage.
// The wiki: the analog output is 0 to 650 counts. Calibrate with known weights to convert to newtons.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int FSR_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(FSR_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(100);
}
