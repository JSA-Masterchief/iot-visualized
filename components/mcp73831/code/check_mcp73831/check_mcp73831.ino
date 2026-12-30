// MCP73831: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("MCP73831: a Li-ion charger chip. Charge only one cell of the matching voltage option.");
}

void loop() {
  delay(1000);
}
