// LF356 JFET op amp: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LF356: needs +/-15 V (max +/-20 V). Not for a 5 V supply.");
}

void loop() {
  delay(1000);
}
