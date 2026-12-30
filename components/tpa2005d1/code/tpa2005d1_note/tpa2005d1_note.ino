// TPA2005D1 class-D amplifier: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TPA2005D1: 2.5 V to 5.5 V supply, SHUTDOWN active low.");
}

void loop() {
  delay(1000);
}
