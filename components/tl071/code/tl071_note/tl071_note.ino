// TL071 single op amp: this model is not wired to the Uno.
// It only prints a reminder of the supply rules.
void setup() {
  Serial.begin(9600);
  Serial.println("TL071: total supply 4.5 V to 40 V. Keep the inputs inside the common-mode range.");
}

void loop() {
  delay(1000);
}
