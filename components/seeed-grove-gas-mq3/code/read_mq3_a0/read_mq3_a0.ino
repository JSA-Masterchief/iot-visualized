// Read the Grove gas sensor (MQ-3) on A0 every second and print the raw value and the voltage.
// The wiki: analog output connected to an analog socket, read on A0. Supply 4.9 to 5.1 V (5 V).
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).
// Let the element warm up for several minutes before trusting the readings.
const int MQ3_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(MQ3_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(1000);
}
