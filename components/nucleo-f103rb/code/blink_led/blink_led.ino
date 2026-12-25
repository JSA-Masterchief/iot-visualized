// Blink the user LED (LED_BUILTIN, on D13) and print a line every half second.
// Serial is USART2 on this board. The ST-LINK chip carries it to the PC as a virtual COM port.
void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  Serial.println("LED on");
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  Serial.println("LED off");
  delay(500);
}
