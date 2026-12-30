// OPA2140 dual op amp: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("OPA2140: 4.5 V to 36 V single or +/-2.25 V to +/-18 V dual.");
}

void loop() {
  delay(1000);
}
