// Humidity monitor on a 20x4 LCD. The SHT31 on the board's SDA and SCL pins gives temperature and
// humidity. The sketch keeps the min and max since the last reset. D8 resets, D9 alarm above 70 % RH.
#include <Wire.h>
#include <Adafruit_SHT31.h>
#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);
Adafruit_SHT31 sht;
const byte RESET_BTN = 8;
const byte ALARM_LED = 9;
const float ALARM_RH = 70.0;

float tMin = 1000, tMax = -1000, hMin = 1000, hMax = -1000;
int lastBtn = HIGH;

void resetRecord() {
  tMin = hMin = 1000;
  tMax = hMax = -1000;
}

void showScreen(float t, float h) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Temp ");
  lcd.print(t, 1);
  lcd.print(" C");
  lcd.setCursor(0, 1);
  lcd.print("Min ");
  lcd.print(tMin, 1);
  lcd.print("  Max ");
  lcd.print(tMax, 1);
  lcd.setCursor(0, 2);
  lcd.print("Humidity ");
  lcd.print(h, 0);
  lcd.print(" %");
  lcd.setCursor(0, 3);
  lcd.print("RH min ");
  lcd.print(hMin, 0);
  lcd.print(" max ");
  lcd.print(hMax, 0);
}

void setup() {
  pinMode(RESET_BTN, INPUT_PULLUP);
  pinMode(ALARM_LED, OUTPUT);
  lcd.begin(20, 4);
  if (!sht.begin(0x44)) {
    lcd.clear();
    lcd.print("SHT31 not found");
    while (true) delay(100);
  }
}

void loop() {
  int b = digitalRead(RESET_BTN);
  if (lastBtn == HIGH && b == LOW) {
    resetRecord();
    delay(200);
  }
  lastBtn = b;

  float t = sht.readTemperature();
  float h = sht.readHumidity();
  if (!isnan(t) && !isnan(h)) {
    if (t < tMin) tMin = t;
    if (t > tMax) tMax = t;
    if (h < hMin) hMin = h;
    if (h > hMax) hMax = h;
    showScreen(t, h);
    digitalWrite(ALARM_LED, h > ALARM_RH ? HIGH : LOW);
  }
  delay(1000);
}
