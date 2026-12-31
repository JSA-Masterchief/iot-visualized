// Unit Power: the Unit has no data pins, so this sketch only blinks the Uno's own LED on D13.
// It shows the Uno is running while the Unit powers a 5 V load from its barrel jack (6 to 24 V, docs).
// Wiring: none. The Grove port's 5 V is an output of the Unit: do not connect the Uno's 5V pin to it.
void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
