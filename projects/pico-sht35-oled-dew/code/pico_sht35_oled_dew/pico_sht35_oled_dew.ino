// Dew point screen: DFRobot SHT35 (I2C 0x44) and SSD1306 OLED (0x3C) on I2C0 (GP4 SDA, GP5 SCL).
// Button GP16 to GND switches between the TEMP/RH view and the dew point view.

#include <Wire.h>
#include <math.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

Adafruit_SSD1306 display(128, 64, &Wire, -1);

const int PIN_BTN = 16;
const uint8_t SHT_ADDR = 0x44;

float tempC = 0;
float rh = 0;
float dewC = 0;
bool sensorOk = false;
bool dewView = false;
bool lastBtn = HIGH;
unsigned long lastReadMs = 0;

bool readSht() {
  Wire.beginTransmission(SHT_ADDR);
  Wire.write(0x2C);
  Wire.write(0x06);
  if (Wire.endTransmission() != 0) return false;
  delay(20);
  if (Wire.requestFrom((int)SHT_ADDR, 6) != 6) return false;
  uint8_t d[6];
  for (int i = 0; i < 6; i++) d[i] = Wire.read();
  uint16_t rawT = ((uint16_t)d[0] << 8) | d[1];
  uint16_t rawH = ((uint16_t)d[3] << 8) | d[4];
  tempC = -45.0 + 175.0 * rawT / 65535.0;
  rh = 100.0 * rawH / 65535.0;
  return true;
}

// Magnus formula: dew point from temperature and relative humidity.
float dewPoint(float t, float h) {
  if (h < 1.0) h = 1.0;
  float gamma = log(h / 100.0) + (17.62 * t) / (243.12 + t);
  return (243.12 * gamma) / (17.62 - gamma);
}

void checkButton() {
  bool now = digitalRead(PIN_BTN);
  if (lastBtn == HIGH && now == LOW) dewView = !dewView;
  lastBtn = now;
}

void drawScreen() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  if (!sensorOk) {
    display.print("SHT35 not found");
    display.setCursor(0, 12);
    display.print("check 0x44 wiring");
  } else if (dewView) {
    display.print("DEW POINT");
    display.setCursor(0, 14);
    display.setTextSize(2);
    display.print(dewC, 1);
    display.print(" C");
    display.setTextSize(1);
    display.setCursor(0, 48);
    display.print("air ");
    display.print(tempC, 1);
    display.print(" C");
  } else {
    display.print("TEMP and HUMIDITY");
    display.setCursor(0, 14);
    display.setTextSize(2);
    display.print(tempC, 1);
    display.print(" C");
    display.setCursor(0, 40);
    display.print(rh, 1);
    display.print(" %RH");
  }
  display.display();
}

void setup() {
  pinMode(PIN_BTN, INPUT_PULLUP);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) {
      // OLED not found at 0x3C
    }
  }
  display.clearDisplay();
  display.display();
}

void loop() {
  checkButton();
  if (millis() - lastReadMs > 1500) {
    lastReadMs = millis();
    sensorOk = readSht();
    if (sensorOk) dewC = dewPoint(tempC, rh);
    drawScreen();
  }
  delay(10);
}
