// Cycle the WS2812 RGB LED on the ESP32-C6-Zero through red, green and blue, one colour a second.
// The LED data line is GPIO8 (Waveshare pinout chart: "WS2812 RGB LED used pin, GP8, DIN").
// rgbLedWrite() is the ESP32 Arduino core 3.x call for WS2812 LEDs, so no library is needed.

void setup() {
  Serial.begin(115200);
  Serial.println("ESP32-C6-Zero RGB test");
}

void loop() {
  rgbLedWrite(8, 40, 0, 0);
  delay(1000);
  rgbLedWrite(8, 0, 40, 0);
  delay(1000);
  rgbLedWrite(8, 0, 0, 40);
  delay(1000);
}
