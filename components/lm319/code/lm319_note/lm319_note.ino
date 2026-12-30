// LM319 dual comparator: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LM319: open-collector outputs need a pull-up resistor.");
}

void loop() {
  delay(1000);
}
