// Colour knob on a Waveshare RP2040 Zero. Knob wiper on GP26 (analog), WS2812
// pixel data on GP2. The knob sets the hue; the pixel shows the colour.
#include <Adafruit_NeoPixel.h>

const int KNOB_PIN = 26;
const int PIXEL_PIN = 2;
const int BRIGHTNESS = 40;     // 0 to 255

Adafruit_NeoPixel pixel(1, PIXEL_PIN, NEO_GRB + NEO_KHZ800);

void setup() {
  analogReadResolution(10);
  pixel.begin();
  pixel.setBrightness(BRIGHTNESS);
  pixel.show();
  Serial.begin(115200);
}

void loop() {
  int raw = analogRead(KNOB_PIN);            // 0 to 1023
  uint16_t hue = (uint32_t)raw * 65535UL / 1023UL;
  pixel.setPixelColor(0, pixel.ColorHSV(hue, 255, 255));
  pixel.show();

  Serial.print("knob ");
  Serial.print(raw);
  Serial.print("  hue ");
  Serial.println(hue);
  delay(30);
}
