// Switch a small load from pin 7 through the transistor, once a second.
// Wiring: see this part's wiring list.

void setup() {
  pinMode(7, OUTPUT);
}

void loop() {
  digitalWrite(7, HIGH); delay(1000);
  digitalWrite(7, LOW);  delay(1000);
}
