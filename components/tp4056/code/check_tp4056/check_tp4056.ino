// TP4056: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TP4056: a Li-ion charger chip. Charge only one 4.2 V cell.");
}

void loop() {
  delay(1000);
}
