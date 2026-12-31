// Switch the SEN-MAG25N electromagnet on for 2.5 s and off for 2.5 s on pin 8 (Joy-IT Arduino example).
void setup() {
  pinMode(8, OUTPUT);
}

void loop() {
  digitalWrite(8, HIGH);
  delay(2500);
  digitalWrite(8, LOW);
  delay(2500);
}
