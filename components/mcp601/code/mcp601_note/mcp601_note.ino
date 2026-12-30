// MCP601 op amp: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("MCP601: single supply 2.7 V to 6.0 V.");
}

void loop() {
  delay(1000);
}
