// Beep the digital buzzer module on D8: 200 ms on, 800 ms off.
// The wiki says the module is driven by high and low levels.
const int BUZZER_PIN = 8;

void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
}

void loop() {
  digitalWrite(BUZZER_PIN, HIGH);
  delay(200);
  digitalWrite(BUZZER_PIN, LOW);
  delay(800);
}
