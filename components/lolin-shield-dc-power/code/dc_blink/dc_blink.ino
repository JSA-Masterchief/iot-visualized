// The DC Power shield has no sensor and no signal lines to the D1 mini except its 5 V output.
// This sketch blinks the D1 mini's own LED (GPIO2, labelled LED on the pinout drawing), so you can see
// the board runs from the DC input.

void setup() {
  pinMode(2, OUTPUT);
}

void loop() {
  digitalWrite(2, HIGH);
  delay(500);
  digitalWrite(2, LOW);
  delay(500);
}
