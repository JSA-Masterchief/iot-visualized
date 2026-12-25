// CMI-1295-0585T wiring: PLUS -> 5 V, MINUS -> D8.
// D8 pulls the buzzer's minus pin to ground when LOW, so it sounds.
// Beeps for 1 s, then waits 2 s, forever.

const int BUZZER = 8;

void setup() {
  pinMode(BUZZER, OUTPUT);
  digitalWrite(BUZZER, HIGH);
}

void loop() {
  digitalWrite(BUZZER, LOW);
  delay(1000);
  digitalWrite(BUZZER, HIGH);
  delay(2000);
}
