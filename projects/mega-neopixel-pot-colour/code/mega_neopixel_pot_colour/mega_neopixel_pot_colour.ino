// Potentiometer colour dial: one WS2812B shows the pot's position as a hue.
// The button (D7) freezes the colour. Data pin D6, pot wiper on A0.
#include <Adafruit_NeoPixel.h>

const byte LED_PIN = 6;
const byte POT_PIN = A0;
const byte BTN = 7;
const byte BRIGHTNESS = 60;     // 0 to 255, keep low for a desk light

Adafruit_NeoPixel pixel(1, LED_PIN, NEO_GRB + NEO_KHZ800);
bool frozen = false;
int lastBtn = HIGH;
uint16_t frozenHue = 0;

void setup() {
  pinMode(BTN, INPUT_PULLUP);
  pixel.begin();
  pixel.setBrightness(BRIGHTNESS);
  pixel.show();
}

void loop() {
  int b = digitalRead(BTN);
  if (lastBtn == HIGH && b == LOW) {
    frozen = !frozen;
    delay(200);                 // crude debounce
  }
  lastBtn = b;

  uint16_t hue;
  if (frozen) {
    hue = frozenHue;
  } else {
    hue = map(analogRead(POT_PIN), 0, 1023, 0, 65535);
    frozenHue = hue;
  }
  pixel.setPixelColor(0, pixel.ColorHSV(hue, 255, 255));
  pixel.show();
  delay(20);
}
