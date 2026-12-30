// REF3030: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("REF3030: a 3.0 V reference. Use it as an ADC reference.");
}

void loop() {
  delay(1000);
}
