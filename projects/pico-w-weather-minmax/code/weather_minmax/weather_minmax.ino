// Weather station with daily min and max on a Pico W.
// BME280 and DS3231 on I2C0 (SDA GP4, SCL GP5), OLED 128x32 on the same bus.
// The button on GP14 flips the screen, and a buzzer on GP15 warns above 30 C.
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <RTClib.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int BUTTON_PIN = 14;
const int BUZZER_PIN = 15;
const float HEAT_WARN_C = 30.0;
const unsigned long SAMPLE_MS = 10000;

Adafruit_BME280 bme;
RTC_DS3231 rtc;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

float tMin = 999, tMax = -999;
DateTime tMinAt, tMaxAt;
int lastDay = -1;
int screen = 0;
bool lastButton = HIGH;
unsigned long lastSample = 0;
float tNow = 0, pNow = 0;

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();

  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);   // no OLED
  }
  if (!bme.begin(0x76) && !bme.begin(0x77)) {
    display.clearDisplay();
    display.setCursor(0, 0);
    display.setTextColor(SSD1306_WHITE);
    display.print("No BME280");
    display.display();
    while (true) delay(1000);
  }
  if (!rtc.begin()) {
    Serial.println("No DS3231 found.");
    while (true) delay(1000);
  }
  if (rtc.lostPower()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));   // sets the time from the compile moment
  }
}

void sample(DateTime now) {
  tNow = bme.readTemperature();
  pNow = bme.readPressure() / 100.0F;
  if (now.day() != lastDay) {            // new day: restart min and max
    lastDay = now.day();
    tMin = tNow;
    tMax = tNow;
    tMinAt = now;
    tMaxAt = now;
  }
  if (tNow < tMin) { tMin = tNow; tMinAt = now; }
  if (tNow > tMax) { tMax = tNow; tMaxAt = now; }
}

void printTime(DateTime t) {
  char buf[6];
  snprintf(buf, sizeof(buf), "%02d:%02d", t.hour(), t.minute());
  display.print(buf);
}

void drawScreen(DateTime now) {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  if (screen == 0) {
    printTime(now);
    display.print("  ");
    display.print(tNow, 1);
    display.print(" C");
    display.setCursor(0, 16);
    display.print(pNow, 0);
    display.print(" hPa");
  } else if (screen == 1) {
    display.print("Max ");
    display.print(tMax, 1);
    display.print(" at ");
    printTime(tMaxAt);
    display.setCursor(0, 16);
    display.print("Min ");
    display.print(tMin, 1);
    display.print(" at ");
    printTime(tMinAt);
  } else {
    display.print("Date ");
    display.print(now.day());
    display.print("/");
    display.print(now.month());
    display.setCursor(0, 16);
    display.print("Year ");
    display.print(now.year());
  }
  display.display();
}

void loop() {
  DateTime now = rtc.now();
  if (millis() - lastSample >= SAMPLE_MS || lastSample == 0) {
    lastSample = millis();
    sample(now);
    digitalWrite(BUZZER_PIN, tNow > HEAT_WARN_C ? HIGH : LOW);
    Serial.print(now.timestamp());
    Serial.print("  ");
    Serial.print(tNow, 2);
    Serial.println(" C");
  }

  bool b = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && b == LOW) {
    screen = (screen + 1) % 3;
    delay(30);
  }
  lastButton = b;

  drawScreen(now);
  delay(50);
}
