// Print a counter over USB serial once a second. No wiring needed.
// The QT Py's only light is a NeoPixel, so this sketch does not blink anything.

void setup() {
  Serial.begin(115200);
  delay(1000);
}

void loop() {
  static unsigned long count = 0;
  Serial.print("tick ");
  Serial.println(count++);
  delay(1000);
}
