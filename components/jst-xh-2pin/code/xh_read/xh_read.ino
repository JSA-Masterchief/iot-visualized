// Read a 2-wire sensor (or a voltage) on a JST XH connector.
// Wiring: JST pin 1 -> GND, JST pin 2 -> A0 (use the pin order on your own cable)

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
