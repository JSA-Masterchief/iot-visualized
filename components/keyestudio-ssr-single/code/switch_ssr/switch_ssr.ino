// Switch the single solid-state relay on D7.
// The wiki says the relay is ON when the control input is LOW (0 to 1.5 V) and OFF when it is HIGH (3 to 5 V).
const int SSR_PIN = 7;

void setup() {
  pinMode(SSR_PIN, OUTPUT);
  digitalWrite(SSR_PIN, HIGH);
}

void loop() {
  digitalWrite(SSR_PIN, LOW);
  delay(2000);
  digitalWrite(SSR_PIN, HIGH);
  delay(2000);
}
