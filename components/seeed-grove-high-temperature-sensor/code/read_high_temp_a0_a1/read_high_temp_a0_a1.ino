// Read the Grove high temperature sensor: probe on A0 (yellow), room (cold junction) on A1 (white).
// The wiki: amplifier output 0 to 3.3 V; the temperature range is -50 to +600 C. This sketch prints the
// volts only; convert them with the calibration in your own test, not a formula from the wiki.
// Wiring: VCC -> 5V (red), GND -> GND (black), PROBE -> A0 (yellow), ROOM -> A1 (white).
const int PROBE_PIN = A0;
const int ROOM_PIN = A1;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float probe = analogRead(PROBE_PIN) * 5.0 / 1023.0;
  float room = analogRead(ROOM_PIN) * 5.0 / 1023.0;
  Serial.print("probe volts ");
  Serial.print(probe, 3);
  Serial.print("  room volts ");
  Serial.println(room, 3);
  delay(1000);
}
