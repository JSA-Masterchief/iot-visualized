// TJA1051T CAN transceiver: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TJA1051T: pair it with a CAN controller (MCP2515) on TXD and RXD.");
}

void loop() {
  delay(1000);
}
