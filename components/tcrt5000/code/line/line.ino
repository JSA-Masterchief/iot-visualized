// TCRT5000: read reflectance on A0.
// Wiring: A -> 220 Ohm -> 5V, K -> GND, C -> A0 and 10 kOhm to 5V, E -> GND
// Low reading = lots of reflection (white), high = little (black).

void setup() {
  Serial.begin(9600);
}

void loop() {
  int v = analogRead(A0);
  Serial.print(v);
  Serial.println(v > 600 ? "  black / nothing" : "  white");
  delay(100);
}
