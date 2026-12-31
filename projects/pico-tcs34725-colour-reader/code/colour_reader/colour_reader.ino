// Colour reader on the Pico. TCS34725 on I2C0 (SDA GP4, SCL GP5). RGB LED
// (common cathode) on PWM pins GP10 (red), GP11 (green), GP12 (blue).
#include <Wire.h>
#include <Adafruit_TCS34725.h>

const int RED_PIN = 10, GREEN_PIN = 11, BLUE_PIN = 12;
Adafruit_TCS34725 tcs = Adafruit_TCS34725(TCS34725_INTEGRATIONTIME_50MS, TCS34725_GAIN_4X);

void setup() {
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  analogWriteRange(255);
  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!tcs.begin()) {
    Serial.println("No TCS34725 found. Check GP4, GP5, 3V3 and GND.");
    while (true) delay(1000);
  }
}

const char* nameOf(uint16_t r, uint16_t g, uint16_t b) {
  if (r > g + 20 && r > b + 20 && g > b && r > 2 * b) return "ORANGE";
  if (r > g && r > b) return "RED";
  if (g > r && g > b) return "GREEN";
  if (b > r && b > g) return "BLUE";
  return "WHITE";
}

void loop() {
  uint16_t r, g, b, c;
  tcs.getRawData(&r, &g, &b, &c);
  if (c == 0) {                       // no light reading yet
    delay(100);
    return;
  }
  // Scale each channel against the clear reading so the LED shows the hue.
  uint16_t maxc = max(r, max(g, b));
  if (maxc == 0) maxc = 1;
  analogWrite(RED_PIN, 255 - (r * 255UL / maxc));
  analogWrite(GREEN_PIN, 255 - (g * 255UL / maxc));
  analogWrite(BLUE_PIN, 255 - (b * 255UL / maxc));

  Serial.print(nameOf(r, g, b));
  Serial.print("  r ");
  Serial.print(r);
  Serial.print(" g ");
  Serial.print(g);
  Serial.print(" b ");
  Serial.println(b);
  delay(300);
}
