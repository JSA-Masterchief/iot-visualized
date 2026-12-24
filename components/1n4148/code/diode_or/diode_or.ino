// Two buttons, one interrupt pin: each button pulls D2 low through a 1N4148 (cathode toward the button).
// Wiring: D2 (INPUT_PULLUP) -> anode of two 1N4148s; each cathode -> a button -> GND

void setup() {
  pinMode(2, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(2) == LOW) { Serial.println("a button is pressed"); delay(200); }
}
