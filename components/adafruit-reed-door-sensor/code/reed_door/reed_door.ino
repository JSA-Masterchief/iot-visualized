// Door sensor: wire A -> D2 (INPUT_PULLUP), wire B -> GND.
// Magnet near = switch closed = LOW.

void setup() {
  pinMode(2, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) == LOW ? "closed" : "open");
  delay(300);
}
