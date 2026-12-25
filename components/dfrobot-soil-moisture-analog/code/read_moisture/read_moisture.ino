// Read the soil moisture probe on A0 and print the raw value with the wiki's band.
// The bands are DFRobot's own (0 to 300 dry, 300 to 700 humid, 700 to 950 water). Calibrate for your probe.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("raw: ");
  Serial.print(raw);
  Serial.print("  ");
  if (raw < 300) {
    Serial.println("dry soil");
  } else if (raw < 700) {
    Serial.println("humid soil");
  } else {
    Serial.println("in water");
  }
  delay(1000);
}
