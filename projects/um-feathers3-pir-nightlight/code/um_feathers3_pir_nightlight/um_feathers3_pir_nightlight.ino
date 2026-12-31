// Motion night light on a FeatherS3 (Unexpected Maker): PIR on IO5, one WS2812 pixel on IO6.
#include <Adafruit_NeoPixel.h>

const int PIR_PIN = 5;
const int PIXEL_PIN = 6;
const unsigned long HOLD_MS = 20000;     // stay lit this long after the last motion
const int MAX_LEVEL = 120;               // brightness of the warm glow, 0 to 255

Adafruit_NeoPixel pixel(1, PIXEL_PIN, NEO_GRB + NEO_KHZ800);
int level = 0;                           // current brightness, moved up and down gradually
unsigned long lastMotion = 0;

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  pixel.begin();
  pixel.show();
  delay(20000);                          // the PIR settles after power-up
}

void loop() {
  if (digitalRead(PIR_PIN) == HIGH) lastMotion = millis();
  bool wantOn = lastMotion != 0 && millis() - lastMotion < HOLD_MS;
  int target = wantOn ? MAX_LEVEL : 0;

  if (level < target) level++;             // fade up or down one step at a time
  if (level > target) level--;

  pixel.setPixelColor(0, pixel.Color(level, level / 2, level / 8));   // warm white
  pixel.show();
  delay(12);
}
