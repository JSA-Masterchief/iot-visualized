// Blink the user LED (LED_BUILTIN, on D13) and print a line every half second.
// Serial is the ST-LINK virtual COM port (LPUART1 on PA2 and PA3).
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
