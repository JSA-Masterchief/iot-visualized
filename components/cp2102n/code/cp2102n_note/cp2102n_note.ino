// CP2102N USB bridge: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("CP2102N: UART pins are 3.3 V; use it with a 3.3 V board.");
}

void loop() {
  delay(1000);
}
