// Read the LiPo voltage on A0 (4.2 V at most, inside the Uno's 0-5 V range).
// Wiring: battery + -> A0, battery - -> GND. The Uno itself still runs from USB.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print(v, 2);
  Serial.println(" V");
  delay(1000);
}
