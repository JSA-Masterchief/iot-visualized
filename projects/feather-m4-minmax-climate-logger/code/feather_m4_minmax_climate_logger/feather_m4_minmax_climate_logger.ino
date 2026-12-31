// Min and max climate logger on the Adafruit Feather M4 Express.
// An SHT31 (temperature, humidity) and a BH1750 (light) share the I2C bus.
// The OLED pages between two views; the page button is on D5, the reset
// button on D6, and the flash LED on D11 blinks on each new record.
#include <Wire.h>
#include <Adafruit_SHT31.h>
#include <BH1750.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int PAGE_BUTTON = 5;
const int RESET_BUTTON = 6;
const int FLASH_LED = 11;

Adafruit_SHT31 sht = Adafruit_SHT31();
BH1750 lightMeter;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

float tMin, tMax, hMin, hMax, luxMin, luxMax;
bool haveRecords = false;
int page = 0;
bool lastPage = HIGH;
bool lastReset = HIGH;
unsigned long lastSample = 0;

void resetRecords(float t, float h, float lx) {
  tMin = tMax = t;
  hMin = hMax = h;
  luxMin = luxMax = lx;
  haveRecords = true;
}

void flash() {
  digitalWrite(FLASH_LED, HIGH);
  delay(80);
  digitalWrite(FLASH_LED, LOW);
}

void drawPage(float t, float h, float lx) {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  if (page == 0) {
    display.print("T ");
    display.print(t, 1);
    display.print(" hi ");
    display.print(tMax, 1);
    display.setCursor(0, 12);
    display.print("T lo ");
    display.print(tMin, 1);
  } else {
    display.print("H ");
    display.print(h, 0);
    display.print("% hi ");
    display.print(hMax, 0);
    display.setCursor(0, 12);
    display.print("lux ");
    display.print(lx, 0);
    display.print(" hi ");
    display.print(luxMax, 0);
  }
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(PAGE_BUTTON, INPUT_PULLUP);
  pinMode(RESET_BUTTON, INPUT_PULLUP);
  pinMode(FLASH_LED, OUTPUT);

  Wire.begin();
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  if (!sht.begin(0x44)) {
    display.clearDisplay();
    display.setCursor(0, 0);
    display.print("NO SHT31");
    display.display();
    while (true) {}
  }
  lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
}

void loop() {
  bool pageBtn = digitalRead(PAGE_BUTTON);
  if (pageBtn == LOW && lastPage == HIGH) {
    page = 1 - page;
    delay(30);
  }
  lastPage = pageBtn;

  bool resetBtn = digitalRead(RESET_BUTTON);
  if (resetBtn == LOW && lastReset == HIGH) {
    haveRecords = false;
    delay(30);
  }
  lastReset = resetBtn;

  if (millis() - lastSample >= 2000) {
    lastSample = millis();
    float t = sht.readTemperature();
    float h = sht.readHumidity();
    float lx = lightMeter.readLightLevel();

    if (!isnan(t) && !isnan(h)) {
      if (!haveRecords) {
        resetRecords(t, h, lx);
      } else {
        bool newRecord = false;
        if (t > tMax) { tMax = t; newRecord = true; }
        if (t < tMin) { tMin = t; newRecord = true; }
        if (h > hMax) { hMax = h; newRecord = true; }
        if (h < hMin) { hMin = h; newRecord = true; }
        if (lx > luxMax) { luxMax = lx; newRecord = true; }
        if (lx < luxMin) { luxMin = lx; newRecord = true; }
        if (newRecord) flash();
      }
      drawPage(t, h, lx);
      Serial.print("T ");
      Serial.print(t, 1);
      Serial.print(" H ");
      Serial.print(h, 0);
      Serial.print(" lux ");
      Serial.println(lx, 0);
    }
  }
  delay(20);
}
