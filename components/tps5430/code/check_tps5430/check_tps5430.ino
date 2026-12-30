// TPS5430: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TPS5430: a buck converter chip, build it from the datasheet circuit.");
}

void loop() {
  delay(1000);
}
