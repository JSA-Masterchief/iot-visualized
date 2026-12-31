// Read the Grove luminance sensor on A0 and print the voltage every second.
// The wiki: linear output 0.0 to 2.3 V for 0 to 1000 lux. The lux value is not computed here.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).
const int LUM_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(LUM_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(1000);
}
