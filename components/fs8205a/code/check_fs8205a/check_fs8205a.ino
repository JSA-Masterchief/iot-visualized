// FS8205A: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("FS8205A: a dual MOSFET for battery protection.");
}

void loop() {
  delay(1000);
}
