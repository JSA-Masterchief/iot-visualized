// MCP2551 CAN transceiver: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("MCP2551: pair it with a CAN controller (MCP2515) on the TXD and RXD pins.");
}

void loop() {
  delay(1000);
}
