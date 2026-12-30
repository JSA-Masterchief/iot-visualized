// TPS61023: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TPS61023: a 0.5 V to 5.5 V input boost converter, build it from the datasheet circuit.");
}

void loop() {
  delay(1000);
}
