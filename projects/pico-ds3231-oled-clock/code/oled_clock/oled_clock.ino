// Big-number clock on a Pico. DS3231 (0x68) and a 128x32 OLED (0x3C) share I2C0
// (SDA GP4, SCL GP5).
#include <Wire.h>
#include <RTClib.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

RTC_DS3231 rtc;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

void setup() {
  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);
  }
  if (!rtc.begin()) {
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 0);
    display.print("No DS3231");
    display.display();
    while (true) delay(1000);
  }
  if (rtc.lostPower()) rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
}

void loop() {
  DateTime now = rtc.now();
  bool colon = (millis() / 500) % 2 == 0;

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(3);
  display.setCursor(12, 0);
  if (now.hour() < 10) display.print('0');
  display.print(now.hour());
  display.print(colon ? ':' : ' ');
  if (now.minute() < 10) display.print('0');
  display.print(now.minute());

  display.setTextSize(1);
  display.setCursor(0, 24);
  display.print(now.year());
  display.print('-');
  if (now.month() < 10) display.print('0');
  display.print(now.month());
  display.print('-');
  if (now.day() < 10) display.print('0');
  display.print(now.day());
  display.display();

  Serial.println(now.timestamp());
  delay(250);
}
