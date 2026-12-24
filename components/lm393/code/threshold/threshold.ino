// LM393 as a light threshold: an LDR divider on 1IN+, a pot on 1IN-, output to D2.
// Wiring: 1OUT -> D2 (INPUT_PULLUP acts as the pull-up), VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) ? "above threshold" : "below threshold");
  delay(300);
}
