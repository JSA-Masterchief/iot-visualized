// MC34063A: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("MC34063A: a switching controller, build the inductor circuit from the datasheet.");
}

void loop() {
  delay(1000);
}
