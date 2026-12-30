// SN65HVD230 CAN transceiver: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("SN65HVD230: 3.3 V CAN transceiver, use with a 3.3 V CAN controller.");
}

void loop() {
  delay(1000);
}
