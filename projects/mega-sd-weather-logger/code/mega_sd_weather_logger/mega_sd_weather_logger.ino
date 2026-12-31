// Weather logger: BME280 and DS3231 write one CSV line per minute to LOG.CSV on a microSD card.
// The LCD shows the live reading. The button (D34) flips the screen to the last saved line.
#include <Wire.h>
#include <SPI.h>
#include <SD.h>
#include <string.h>
#include <RTClib.h>
#include <Adafruit_BME280.h>
#include <LiquidCrystal.h>

Adafruit_BME280 bme;
RTC_DS3231 rtc;
LiquidCrystal lcd(40, 41, 42, 43, 44, 45);
const byte SD_CS = 53;
const byte SHOW_BTN = 34;
const unsigned long LOG_EVERY_MS = 60000UL;
const char LOG_NAME[] = "LOG.CSV";

bool sdOk = false;
unsigned long lastLog = 0;
int lastBtn = HIGH;
bool showSaved = false;
char savedLine[48] = "nothing saved yet";

void writeLine(DateTime t, float tC, float hum, float hPa) {
  char tBuf[8], hBuf[8], pBuf[9], line[64];
  dtostrf(tC, 0, 1, tBuf);
  dtostrf(hum, 0, 1, hBuf);
  dtostrf(hPa, 0, 1, pBuf);
  sprintf(line, "%04d-%02d-%02d %02d:%02d,%s,%s,%s", t.year(), t.month(), t.day(),
          t.hour(), t.minute(), tBuf, hBuf, pBuf);
  if (!SD.exists(LOG_NAME)) {
    File h = SD.open(LOG_NAME, FILE_WRITE);
    if (h) { h.println("time,temp_c,humidity_pct,pressure_hpa"); h.close(); }
  }
  File f = SD.open(LOG_NAME, FILE_WRITE);       // appends to the end
  if (f) {
    f.println(line);
    f.close();
  }
  strncpy(savedLine, line, 47);
  savedLine[47] = 0;
}

void showScreen(DateTime now, float tC, float hum, float hPa) {
  char buf[21];
  lcd.clear();
  lcd.setCursor(0, 0);
  if (showSaved) {
    lcd.print("Last saved:");
    lcd.setCursor(0, 1);
    lcd.print(savedLine);
  } else {
    sprintf(buf, "%02d:%02d:%02d", now.hour(), now.minute(), now.second());
    lcd.print(buf);
    lcd.setCursor(0, 1);
    lcd.print("Temp ");
    lcd.print(tC, 1);
    lcd.print(" C");
    lcd.setCursor(0, 2);
    lcd.print("Hum ");
    lcd.print(hum, 0);
    lcd.print("%  Pres ");
    lcd.print(hPa, 0);
  }
  lcd.setCursor(0, 3);
  lcd.print(sdOk ? "SD OK" : "SD missing");
}

void setup() {
  pinMode(SHOW_BTN, INPUT_PULLUP);
  lcd.begin(20, 4);
  if (!bme.begin(0x77) || !rtc.begin()) {
    lcd.clear();
    lcd.print("Check BME280 and RTC");
    while (true) delay(100);
  }
  // rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));   // uncomment once, upload, then comment out
  sdOk = SD.begin(SD_CS);
}

void loop() {
  int b = digitalRead(SHOW_BTN);
  if (lastBtn == HIGH && b == LOW) showSaved = !showSaved;
  lastBtn = b;

  DateTime now = rtc.now();
  float tC = bme.readTemperature();
  float hum = bme.readHumidity();
  float hPa = bme.readPressure() / 100.0;

  if (sdOk && millis() - lastLog >= LOG_EVERY_MS) {
    writeLine(now, tC, hum, hPa);
    lastLog = millis();
  }
  showScreen(now, tC, hum, hPa);
  delay(200);
}
