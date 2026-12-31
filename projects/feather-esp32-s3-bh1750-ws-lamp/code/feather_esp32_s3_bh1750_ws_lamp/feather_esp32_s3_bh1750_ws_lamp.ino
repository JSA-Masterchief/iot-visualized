// Night lamp that follows the light on a Feather ESP32-S3: BH1750 on the default I2C pins,
// one WS2812 pixel on pin 6.
#include <Wire.h>
#include <BH1750.h>
#include <Adafruit_NeoPixel.h>

const int PIXEL_PIN = 6;
const float DARK_LUX = 5.0;      // at or below this the lamp is at full warmth
const float BRIGHT_LUX = 150.0;  // at or above this the lamp is off

BH1750 light;
Adafruit_NeoPixel pixel(1, PIXEL_PIN, NEO_GRB + NEO_KHZ800);

void setup() {
  Serial.begin(115200);
  Wire.begin();                  // default Feather ESP32-S3 I2C pins
  light.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
  pixel.begin();
  pixel.show();
}

void loop() {
  float lux = light.readLightLevel();
  // 0 at bright, 1 at dark: a straight line between the two limits.
  float dark = constrain((BRIGHT_LUX - lux) / (BRIGHT_LUX - DARK_LUX), 0.0, 1.0);
  uint8_t bright = (uint8_t)(dark * 120);
  uint8_t r = bright;
  uint8_t g = bright / 2;                       // warm white: more red and green than blue
  uint8_t b = bright / 6;
  pixel.setPixelColor(0, pixel.Color(r, g, b));
  pixel.show();

  Serial.print("lux "); Serial.print(lux, 1);
  Serial.print("  lamp "); Serial.println(bright);
  delay(300);
}
