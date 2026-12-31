// Time-of-day light on an ESP32-S3: DS3231 on I2C (SDA GPIO10, SCL GPIO9); the on-board RGB LED shows the hour.
#include <Wire.h>
#include <RTClib.h>

#ifndef RGB_BUILTIN
#define RGB_BUILTIN 48      // on-board RGB LED of the ESP32-S3-DevKitC-1
#endif

const int SDA_PIN = 10;
const int SCL_PIN = 9;
const int LED_PIN = RGB_BUILTIN;

RTC_DS3231 rtc;

void colourForHour(int h, uint8_t &r, uint8_t &g, uint8_t &b) {
  if (h >= 22 || h < 6) { r = 0;   g = 0;   b = 40; }    // night: dim deep blue
  else if (h < 9)       { r = 120; g = 50;  b = 10; }    // breakfast: warm
  else if (h < 17)      { r = 60;  g = 60;  b = 60; }    // day: soft white
  else                  { r = 120; g = 40;  b = 0;  }    // evening: orange
}

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  if (!rtc.begin()) {
    Serial.println("DS3231 not found: check the wires");
    while (true) delay(1000);
  }
  if (rtc.lostPower()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));   // set the clock to the upload time
    Serial.println("clock set to the upload time");
  }
}

void loop() {
  DateTime now = rtc.now();
  uint8_t r, g, b;
  colourForHour(now.hour(), r, g, b);
  rgbLedWrite(LED_PIN, r, g, b);

  Serial.print(now.year()); Serial.print('-');
  Serial.print(now.month()); Serial.print('-');
  Serial.print(now.day()); Serial.print(' ');
  Serial.print(now.hour()); Serial.print(':');
  if (now.minute() < 10) Serial.print('0');
  Serial.print(now.minute()); Serial.print(':');
  if (now.second() < 10) Serial.print('0');
  Serial.println(now.second());
  delay(1000);
}
