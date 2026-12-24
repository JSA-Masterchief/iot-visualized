// Detect whether a plug is in the jack using its switch contact.
// Wiring: SWITCH -> D2 (INPUT_PULLUP); SLEEVE -> GND
// With no plug, the switch touches the sleeve (reads LOW); a plug pushes it away (reads HIGH).

void setup() {
  pinMode(2, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) ? "plug in" : "no plug");
  delay(500);
}
