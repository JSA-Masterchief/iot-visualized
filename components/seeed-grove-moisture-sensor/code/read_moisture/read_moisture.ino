// Grove moisture sensor on A0. The wiki's bands for the raw reading are: dry 0 to 300,
// humid 300 to 700, in water 700 to 950.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC left unconnected).

const int SENSOR_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int v = analogRead(SENSOR_PIN);
  Serial.print("moisture reading: ");
  Serial.print(v);
  if (v < 300) {
    Serial.println(" (dry)");
  } else if (v < 700) {
    Serial.println(" (humid)");
  } else {
    Serial.println(" (in water)");
  }
  delay(1000);
}
