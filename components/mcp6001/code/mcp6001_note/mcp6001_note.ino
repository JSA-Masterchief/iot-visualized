// MCP6001 op amp: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("MCP6001: single supply 1.8 V to 6.0 V.");
}

void loop() {
  delay(1000);
}
