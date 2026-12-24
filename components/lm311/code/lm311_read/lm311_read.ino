// LM311 output read on D2 (internal pull-up), emitter to ground.
// Wiring: COL OUT -> D2, EMIT OUT -> GND, VCC+ -> 5V, VCC- -> GND

void setup() {
  pinMode(2, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) ? "IN+ below IN-" : "IN+ above IN-");
  delay(300);
}
