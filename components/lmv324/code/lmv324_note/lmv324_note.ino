// LMV324 quad op amp: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LMV324: supply 2.7 V to 5.5 V only.");
}

void loop() {
  delay(1000);
}
