// Read the Grove EMG detector on A0 and print the raw count and the volts.
// The wiki: the standby output is about 1.5 V and the maximum is 3.3 V. Centre your readings on the standby level.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (the wiki's demo uses A0). Keep the 3.3 V maximum in mind.

const int EMG_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(EMG_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(20);
}
