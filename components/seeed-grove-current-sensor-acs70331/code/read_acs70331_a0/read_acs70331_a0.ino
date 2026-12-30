// Read the Grove ±5 A DC/AC current sensor (ACS70331) on A0 and print the volts.
// The wiki's table says 200 mV/A typical; its FAQ says 200 mA/V. Calibrate with a known current first.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0. The measured circuit goes through the screw terminals.

const int CURRENT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(CURRENT_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(500);
}
