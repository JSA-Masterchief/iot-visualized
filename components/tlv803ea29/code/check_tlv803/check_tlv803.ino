// TLV803EA29: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TLV803EA29: a supervisor with an open-drain RESET. Pull RESET up.");
}

void loop() {
  delay(1000);
}
