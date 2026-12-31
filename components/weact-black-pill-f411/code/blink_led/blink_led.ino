// Blink the on-board LED (LED_BUILTIN) and print a line every half second.
void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  Serial.println("LED high");
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  Serial.println("LED low");
  delay(500);
}
