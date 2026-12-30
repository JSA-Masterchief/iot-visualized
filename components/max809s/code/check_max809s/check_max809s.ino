// MAX809S: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("MAX809S: a reset monitor for a 3.3 V supply.");
}

void loop() {
  delay(1000);
}
