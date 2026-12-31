// Clock and alarm on the UNO R4 Minima. A DS3231 keeps the time, a 3x4 keypad sets it.
// * then HHMM then # sets the clock time. 1 then HHMM then # sets the alarm. # silences the alarm.
#include <Wire.h>
#include <RTClib.h>
#include <Keypad.h>
#include <LiquidCrystal.h>

RTC_DS3231 rtc;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);

const byte ROWS = 4;
const byte COLS = 3;
char keymap[ROWS][COLS] = {
  {'1', '2', '3'},
  {'4', '5', '6'},
  {'7', '8', '9'},
  {'*', '0', '#'}
};
byte rowPins[ROWS] = {6, 7, 8, 9};
byte colPins[COLS] = {A0, A1, A2};
Keypad pad = Keypad(makeKeymap(keymap), rowPins, colPins, ROWS, COLS);

const byte BUZZ_PIN = 10;
const byte ALARM_LED = A3;
const unsigned long RING_MS = 60000UL;

int alarmHour = 7;
int alarmMin = 0;
bool alarmOn = false;
bool ringing = false;
unsigned long ringStart = 0;
char mode = 0;                    // 0 none, 'C' clock, 'A' alarm
int typed = 0;
int digits = 0;
int lastMin = -1;

void showScreen(DateTime now) {
  char buf[21];
  lcd.setCursor(0, 0);
  sprintf(buf, "%02d:%02d:%02d", now.hour(), now.minute(), now.second());
  lcd.print(buf);
  lcd.print("       ");
  lcd.setCursor(0, 1);
  sprintf(buf, "Alarm %02d:%02d %s", alarmHour, alarmMin, alarmOn ? "on " : "off");
  lcd.print(buf);
  lcd.setCursor(0, 2);
  if (mode == 'C') {
    sprintf(buf, "Set clock: %04d", typed);
  } else if (mode == 'A') {
    sprintf(buf, "Set alarm: %04d", typed);
  } else {
    sprintf(buf, "* clock  1 alarm   ");
  }
  lcd.print(buf);
  lcd.setCursor(0, 3);
  lcd.print(ringing ? "ALARM! press #    " : "# silences alarm   ");
}

void applyTyped() {
  int h = typed / 100;
  int m = typed % 100;
  if (h > 23 || m > 59) return;
  if (mode == 'C') {
    DateTime n = rtc.now();
    rtc.adjust(DateTime(n.year(), n.month(), n.day(), h, m, 0));
  } else if (mode == 'A') {
    alarmHour = h;
    alarmMin = m;
    alarmOn = true;
  }
}

void setup() {
  pinMode(BUZZ_PIN, OUTPUT);
  pinMode(ALARM_LED, OUTPUT);
  lcd.begin(20, 4);
  if (!rtc.begin()) {
    lcd.clear();
    lcd.print("No clock found");
    while (true) delay(100);
  }
  // rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));   // uncomment once, upload, then comment out
}

void loop() {
  char k = pad.getKey();
  if (k) {
    if (mode == 0) {
      if (k == '*') { mode = 'C'; typed = 0; digits = 0; }        // set the clock
      else if (k == '1') { mode = 'A'; typed = 0; digits = 0; }   // set the alarm
      else if (k == '#') {                                        // silence the alarm
        ringing = false;
        digitalWrite(BUZZ_PIN, LOW);
        digitalWrite(ALARM_LED, LOW);
      }
    } else if (k >= '0' && k <= '9') {
      if (digits < 4) {
        typed = typed * 10 + (k - '0');
        digits++;
      }
    } else if (k == '#' && digits == 4) {
      applyTyped();
      mode = 0;
    } else if (k == '*') {
      mode = 0;                                                   // cancel the setting
    }
  }

  DateTime now = rtc.now();
  if (now.minute() != lastMin) {
    lastMin = now.minute();
    if (alarmOn && now.hour() == alarmHour && now.minute() == alarmMin) {
      ringing = true;
      ringStart = millis();
    }
  }
  if (ringing && millis() - ringStart > RING_MS) ringing = false;
  if (ringing) {
    tone(BUZZ_PIN, 1800, 250);
    digitalWrite(ALARM_LED, (millis() / 250) % 2);
  } else {
    noTone(BUZZ_PIN);
    digitalWrite(ALARM_LED, LOW);
  }

  showScreen(now);
  delay(150);
}
