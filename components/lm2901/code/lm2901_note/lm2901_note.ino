// LM2901 quad comparator: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LM2901: open-collector outputs. Add a pull-up resistor to the supply.");
}

void loop() {
  delay(1000);
}
