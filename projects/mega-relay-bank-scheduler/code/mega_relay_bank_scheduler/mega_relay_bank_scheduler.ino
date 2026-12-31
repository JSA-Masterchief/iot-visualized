// Four-channel relay timer. A DS3231 clock switches relay channels on at set hours.
// NEXT (D34) picks a channel. SET (D35) adds one hour to its ON hour; holding SET for 1.5 s
// switches between editing the ON hour and the OFF hour. Settings are saved in EEPROM.
#include <Wire.h>
#include <RTClib.h>
#include <EEPROM.h>
#include <LiquidCrystal.h>

RTC_DS3231 rtc;
LiquidCrystal lcd(40, 41, 42, 43, 44, 45);
const byte RELAY_PIN[4] = {30, 31, 32, 33};
const byte NEXT_BTN = 34;
const byte SET_BTN = 35;
const byte STATUS_LED = 36;

struct Slot {
  byte onHour;
  byte offHour;
};
Slot slots[4];
byte selected = 0;
bool editOff = false;
int lastNext = HIGH;
int lastSet = HIGH;
unsigned long setDownAt = 0;

void loadSlots() {
  EEPROM.get(0, slots);
  for (byte i = 0; i < 4; i++) {
    if (slots[i].onHour > 23 || slots[i].offHour > 23) {   // empty EEPROM
      slots[i].onHour = 8;
      slots[i].offHour = 18;
    }
  }
}

void saveSlots() {
  EEPROM.put(0, slots);
}

bool shouldBeOn(const Slot &s, byte h) {
  if (s.onHour == s.offHour) return false;
  if (s.onHour < s.offHour) return h >= s.onHour && h < s.offHour;
  return h >= s.onHour || h < s.offHour;     // runs past midnight
}

void showScreen(DateTime now) {
  char buf[21];
  lcd.clear();
  lcd.setCursor(0, 0);
  sprintf(buf, "%02d:%02d:%02d", now.hour(), now.minute(), now.second());
  lcd.print(buf);

  // Show the selected channel and the one after it.
  for (byte row = 0; row < 2; row++) {
    byte ch = (selected + row) % 4;
    bool on = shouldBeOn(slots[ch], now.hour());
    lcd.setCursor(0, row + 1);
    lcd.print(row == 0 ? '>' : ' ');
    sprintf(buf, "CH%d ON %02d OFF %02d %s", ch + 1, slots[ch].onHour, slots[ch].offHour,
            on ? "ON " : "off");
    lcd.print(buf);
  }
  lcd.setCursor(0, 3);
  lcd.print(editOff ? "Editing OFF hour" : "Editing ON hour");
}

void setup() {
  pinMode(NEXT_BTN, INPUT_PULLUP);
  pinMode(SET_BTN, INPUT_PULLUP);
  pinMode(STATUS_LED, OUTPUT);
  for (byte i = 0; i < 4; i++) pinMode(RELAY_PIN[i], OUTPUT);
  lcd.begin(20, 4);
  loadSlots();
  if (!rtc.begin()) {
    lcd.clear();
    lcd.print("No clock found");
    while (true) delay(100);
  }
  // rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));   // uncomment once, upload, then comment out again
}

void loop() {
  int n = digitalRead(NEXT_BTN);
  if (lastNext == HIGH && n == LOW) selected = (selected + 1) % 4;
  lastNext = n;

  int s = digitalRead(SET_BTN);
  if (lastSet == HIGH && s == LOW) setDownAt = millis();
  if (lastSet == LOW && s == HIGH) {
    byte *hour = editOff ? &slots[selected].offHour : &slots[selected].onHour;
    if (millis() - setDownAt >= 1500) {
      editOff = !editOff;
    } else {
      *hour = (*hour + 1) % 24;
      saveSlots();
    }
  }
  lastSet = s;

  DateTime now = rtc.now();
  bool anyOn = false;
  for (byte i = 0; i < 4; i++) {
    bool on = shouldBeOn(slots[i], now.hour());
    digitalWrite(RELAY_PIN[i], on ? HIGH : LOW);
    if (i == selected && on) anyOn = true;
  }
  digitalWrite(STATUS_LED, anyOn ? HIGH : LOW);

  showScreen(now);
  delay(100);
}
