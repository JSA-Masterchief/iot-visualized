// RTC alarm clock: a DS3231 keeps the time, a 16x2 LCD shows it, and a buzzer sounds at the alarm time.
// Wiring: DS3231 Vin -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA
//         LCD VSS -> GND_1, VDD -> 5V, V0 -> pot wiper, RS -> D12, RW -> GND_2, E -> D11,
//             D4 -> D5, D5 -> D4, D6 -> D3, D7 -> D2, A -> 5V via 220 Ohm, K -> GND_3
//         pot: CCW -> GND_2, CW -> 5V, WIPER -> LCD V0
//         Grove buzzer: VCC -> 5V, GND -> GND_1, SIG -> D6
// Libraries: "RTClib" (LiquidCrystal ships with the Arduino IDE)

#include <Wire.h>
#include <RTClib.h>
#include <LiquidCrystal.h>

RTC_DS3231 rtc;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);      // RS, E, D4, D5, D6, D7

const int BUZZER_PIN = 6;
const int ALARM_HOUR = 7;                   // 24-hour clock
const int ALARM_MIN = 30;

void twoDigits(int n) {
  if (n < 10) lcd.print('0');
  lcd.print(n);
}

void setup() {
  lcd.begin(16, 2);
  pinMode(BUZZER_PIN, OUTPUT);
  if (!rtc.begin()) {
    lcd.print("No RTC found");
    while (true) {}
  }
  if (rtc.lostPower()) {                    // new or flat coin cell: set the time
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  }
}

void loop() {
  DateTime now = rtc.now();

  lcd.setCursor(0, 0);
  lcd.print("Time ");
  twoDigits(now.hour());
  lcd.print(':');
  twoDigits(now.minute());
  lcd.print(':');
  twoDigits(now.second());

  bool ringing = (now.hour() == ALARM_HOUR && now.minute() == ALARM_MIN);
  lcd.setCursor(0, 1);
  if (ringing) {
    lcd.print("WAKE UP!        ");
    if (now.second() % 2 == 0) tone(BUZZER_PIN, 2300);   // beep on even seconds
    else noTone(BUZZER_PIN);
  } else {
    noTone(BUZZER_PIN);
    lcd.print("Alarm ");
    twoDigits(ALARM_HOUR);
    lcd.print(':');
    twoDigits(ALARM_MIN);
    lcd.print("      ");
  }
  delay(300);
}
