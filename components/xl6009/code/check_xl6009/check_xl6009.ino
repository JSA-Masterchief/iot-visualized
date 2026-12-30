// XL6009: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("XL6009: a boost/buck-boost converter chip, build it from the datasheet circuit.");
}

void loop() {
  delay(1000);
}
