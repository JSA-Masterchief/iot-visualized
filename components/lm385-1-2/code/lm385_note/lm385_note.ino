// LM385-1.2: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LM385-1.2: a 1.235 V two-terminal reference. Feed it through a resistor.");
}

void loop() {
  delay(1000);
}
