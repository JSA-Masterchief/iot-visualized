// Desk clock on a Pico. DS3231 (0x68) and a 4-digit 7-segment backpack (0x70) on
// I2C0 (SDA GP4, SCL GP5). The colon blinks once a second.
#include <Wire.h>
#include <RTClib.h>
#include <Adafruit_LEDBackpack.h>
#include <Adafruit_GFX.h>

RTC_DS3231 rtc;
Adafruit_7segment seg = Adafruit_7segment();
int lastMinute = -1;

void setup() {
  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!rtc.begin()) {
    Serial.println("No DS3231 found.");
    while (true) delay(1000);
  }
  seg.begin(0x70);
  seg.setBrightness(6);
  if (rtc.lostPower()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));   // compile time, a close guess
  }
}

void loop() {
  DateTime now = rtc.now();
  int hour = now.hour();
  int minute = now.minute();
  bool colonOn = (millis() / 500) % 2 == 0;     // blink twice a second

  seg.clear();
  seg.writeDigitNum(0, hour / 10 > 0 ? hour / 10 : 0);
  seg.writeDigitNum(1, hour % 10);
  seg.writeDigitNum(3, minute / 10);
  seg.writeDigitNum(4, minute % 10);
  seg.drawColon(colonOn);
  seg.writeDisplay();

  if (minute != lastMinute) {
    lastMinute = minute;
    Serial.println(now.timestamp(DateTime::TIMESTAMP_TIME));
  }
  delay(100);
}
