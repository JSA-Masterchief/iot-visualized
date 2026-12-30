// Read the Grove 10 A DC current sensor (ACS725) on A0 and print the volts.
// The wiki: 264 mV/A typical, 0 to 10 A range. Measure the output at 0 A first to find the zero offset.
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
