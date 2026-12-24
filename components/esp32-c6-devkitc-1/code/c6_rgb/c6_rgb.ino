// ESP32-C6-DevKitC-1: cycle the RGB LED (GPIO8) through red, green and blue.
// The RGB LED is driven by one GPIO through a built-in chip: neopixelWrite(pin, red, green, blue).
// Nothing to wire: the LED is on the board.

const int RGB_PIN = 8;

void setup() {}

void loop() {
  neopixelWrite(RGB_PIN, 40, 0, 0);
  delay(500);
  neopixelWrite(RGB_PIN, 0, 40, 0);
  delay(500);
  neopixelWrite(RGB_PIN, 0, 0, 40);
  delay(500);
}
