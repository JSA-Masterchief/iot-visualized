// BQ24075: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("BQ24075: a Li-ion charger with power path. Charge only one 4.2 V cell.");
}

void loop() {
  delay(1000);
}
