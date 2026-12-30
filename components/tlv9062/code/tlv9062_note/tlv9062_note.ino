// TLV9062 dual op amp: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TLV9062: single supply 1.8 V to 5.5 V.");
}

void loop() {
  delay(1000);
}
