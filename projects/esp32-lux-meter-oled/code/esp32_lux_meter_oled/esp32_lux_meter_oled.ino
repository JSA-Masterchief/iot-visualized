// Lux meter with an OLED label, on an Adafruit ESP32 Feather V2.
// VEML7700 and SSD1306 OLED share the I2C bus (feather SCL and SDA pins).

#include <Wire.h>
#include <Adafruit_VEML7700.h>
#include <Adafruit_SSD1306.h>

Adafruit_VEML7700 veml;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

const char *label(float lux) {
  if (lux < 10) return "dark";
  if (lux < 150) return "dim room";
  if (lux < 500) return "office";
  if (lux < 10000) return "daylight";
  return "sun";
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
  if (!veml.begin()) Serial.println("VEML7700 not found");
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
}

void loop() {
  float lux = veml.readLux();

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.print(lux, 0);
  display.print(" lx");
  display.setTextSize(1);
  display.setCursor(0, 22);
  display.print(label(lux));
  display.display();

  Serial.printf("%.1f lux  (%s)\n", lux, label(lux));
  delay(500);
}
