// Sound mood light: green when quiet, yellow and red as the room gets louder.
// Wiring: sound SIG -> A0, VCC -> 5V, GND -> GND_1
//         WS2812B VDD -> 5V, VSS -> GND_2, DIN -> D6
// Library: Adafruit NeoPixel

#include <Adafruit_NeoPixel.h>

const int SOUND = A0;
const int DATA_PIN = 6;
const int COUNT = 1;
Adafruit_NeoPixel pixel(COUNT, DATA_PIN, NEO_GRB + NEO_KHZ800);

int soundLevel() {
  // The sensor's output is a level that rises with noise: find the peak over 50 ms.
  int lo = 1023, hi = 0;
  unsigned long start = millis();
  while (millis() - start < 50) {
    int v = analogRead(SOUND);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  return hi - lo;
}

void setup() {
  pixel.begin();
  pixel.setBrightness(60);
  pixel.show();
  Serial.begin(9600);
}

void loop() {
  int level = constrain(map(soundLevel(), 0, 300, 0, 255), 0, 255);
  // green (quiet) fades to red (loud)
  pixel.setPixelColor(0, pixel.Color(level, 255 - level, 0));
  pixel.show();
  Serial.println(level);
  delay(30);
}
