// Blink the board's own LED and print a counter over USB serial.
// No wiring needed. The LED is the one Adafruit labels as pin 13.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  delay(1000);
}

void loop() {
  static unsigned long count = 0;
  digitalWrite(LED_BUILTIN, HIGH);
  Serial.print("tick ");
  Serial.println(count++);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
