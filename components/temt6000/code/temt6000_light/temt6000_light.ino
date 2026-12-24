// TEMT6000 wiring: C -> 5V, E -> A0 and E -> GND through 10 kOhm.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int light = analogRead(A0);
  Serial.print("light: ");
  Serial.println(light);
  delay(300);
}
