// Altimeter with a zero button, on an ESP32 DevKitC.
// BMP280 (0x77) and OLED (0x3C) on the I2C bus: SDA GPIO21, SCL GPIO22.
// Button on GPIO17 (to GND) sets the current height as zero.

#include <Wire.h>
#include <Adafruit_BMP280.h>
#include <Adafruit_SSD1306.h>

const float SEA_LEVEL_HPA = 1013.25;   // replace with the local sea-level pressure
const int BTN_PIN = 17;

Adafruit_BMP280 bmp;
Adafruit_SSD1306 display(128, 32, &Wire, -1);
float zeroM = 0;
bool lastBtn = HIGH;

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  Wire.begin(21, 22);
  if (!bmp.begin(0x77)) Serial.println("BMP280 not found at 0x77");
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  zeroM = bmp.readAltitude(SEA_LEVEL_HPA);
}

void loop() {
  bool b = digitalRead(BTN_PIN);
  float absM = bmp.readAltitude(SEA_LEVEL_HPA);
  float hPa = bmp.readPressure() / 100.0;

  if (lastBtn == HIGH && b == LOW) {
    zeroM = absM;
    Serial.println("Zero set");
  }
  lastBtn = b;

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("Height ");
  display.print(absM, 0);
  display.print(" m abs");
  display.setCursor(0, 11);
  display.print("Rel ");
  display.print(absM - zeroM, 1);
  display.print(" m (btn=zero)");
  display.setCursor(0, 22);
  display.print(hPa, 1);
  display.print(" hPa");
  display.display();

  Serial.printf("abs %.1f m  rel %.1f m  %.1f hPa\n", absM, absM - zeroM, hPa);
  delay(300);
}
