// TEPT5600 wiring: C -> 5V, E -> A0 and E -> GND through 10 kOhm.
// Prints a 0-1023 reading; more light gives a bigger number.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int light = analogRead(A0);
  Serial.print("light: ");
  Serial.println(light);
  delay(300);
}
