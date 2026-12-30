// MCP6004 quad op amp: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("MCP6004: VDD on pin 4, VSS on pin 11, 1.8 V to 6.0 V.");
}

void loop() {
  delay(1000);
}
