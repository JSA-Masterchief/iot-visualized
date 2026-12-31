// Mood light on an ESP32-S2: one WS2812 pixel on GPIO13, mode button on GPIO14 to GND.
#include <Adafruit_NeoPixel.h>

const int PIXEL_PIN = 13;
const int BUTTON_PIN = 14;
const int BRIGHTNESS = 60;
const int MODES = 4;

Adafruit_NeoPixel pixel(1, PIXEL_PIN, NEO_GRB + NEO_KHZ800);
int mode = 0;
bool lastButton = HIGH;

void showColour(uint8_t r, uint8_t g, uint8_t b) {
  pixel.setPixelColor(0, pixel.Color(r, g, b));
  pixel.show();
}

// Colour wheel: position 0 to 255 gives red, green, blue in turn.
uint32_t wheel(uint8_t pos) {
  if (pos < 85) return pixel.Color(255 - pos * 3, pos * 3, 0);
  if (pos < 170) { pos -= 85; return pixel.Color(0, 255 - pos * 3, pos * 3); }
  pos -= 170;
  return pixel.Color(pos * 3, 0, 255 - pos * 3);
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pixel.begin();
  pixel.setBrightness(BRIGHTNESS);
  pixel.show();
}

void loop() {
  bool button = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && button == LOW) {   // a press moves to the next mood
    mode = (mode + 1) % MODES;
    delay(30);                                 // simple debounce
  }
  lastButton = button;

  static uint8_t hue = 0;
  unsigned long t = millis();
  if (mode == 0) {                             // warm glow
    showColour(255, 120, 30);
  } else if (mode == 1) {                      // cool blue
    showColour(40, 120, 255);
  } else if (mode == 2) {                      // breathing pulse in blue-violet
    float level = (sin(t / 600.0) + 1.0) / 2.0;
    showColour(60 * level, 20 * level, 255 * level);
  } else {                                     // rainbow that moves along
    pixel.setPixelColor(0, wheel(hue));
    pixel.show();
    hue++;
  }
  delay(20);
}
