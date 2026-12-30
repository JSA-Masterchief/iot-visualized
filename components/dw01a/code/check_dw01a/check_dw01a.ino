// DW01A: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("DW01A: a protection IC for one Li-ion cell, used with two MOSFETs.");
}

void loop() {
  delay(1000);
}
