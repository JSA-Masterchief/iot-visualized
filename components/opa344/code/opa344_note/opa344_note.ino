// OPA344 op amp: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("OPA344: single supply 2.7 V to 5.5 V (operates from 2.5 V).");
}

void loop() {
  delay(1000);
}
