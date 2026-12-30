// LM336-2.5: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LM336-2.5: a 2.5 V shunt reference. Feed it through a resistor.");
}

void loop() {
  delay(1000);
}
