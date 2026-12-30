// LM4875 audio power amplifier: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LM4875: 2.7 V to 5.5 V supply. Drive DC Vol/SD low to shut down.");
}

void loop() {
  delay(1000);
}
