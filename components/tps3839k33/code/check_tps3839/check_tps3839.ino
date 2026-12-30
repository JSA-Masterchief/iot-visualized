// TPS3839K33: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TPS3839K33: a supply monitor for a 3.3 V rail.");
}

void loop() {
  delay(1000);
}
