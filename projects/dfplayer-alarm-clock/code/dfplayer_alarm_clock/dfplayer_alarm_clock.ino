// MP3 alarm clock: DS1307 time, DFPlayer Mini plays folder 01 track 001; alarm and on/off saved to EEPROM.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot
//         DS1307 breakout 5V -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (CR1220 cell)
//         DFPlayer P1 -> 5V, P7 -> GND_1, P2 (RX) -> A3 through 1 kOhm, P3 (TX) -> A2, speaker -> P8 and P6
//         SET button leg 1a -> D6, UP button leg 1a -> D7, diagonal legs 2b -> GND_1
// Libraries: "RTClib", "DFRobotDFPlayerMini", "LiquidCrystal"  (SoftwareSerial and EEPROM ship with the IDE)

#include <Wire.h>
#include <RTClib.h>
#include <SoftwareSerial.h>
#include <DFRobotDFPlayerMini.h>
#include <LiquidCrystal.h>
#include <EEPROM.h>

RTC_DS1307 rtc;
SoftwareSerial mySerial(A2, A3);         // RX from the DFPlayer's TX, TX to its RX
DFRobotDFPlayerMini player;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

const int SET_BUTTON = 6;
const int UP_BUTTON = 7;
const int EE_HOUR = 0;
const int EE_MINUTE = 1;
const int EE_ON = 2;
int alarmHour = 7;
int alarmMinute = 0;
bool alarmOn = true;
int screen = 0;                          // 0 clock, 1 hour, 2 minute, 3 on/off
bool ringing = false;
unsigned long snoozeUntil = 0;
int lastRingKey = -1;                    // hour*60+minute of the last ring, so it rings once a minute

bool pressed(int pin) {
  if (digitalRead(pin) == LOW) {
    delay(30);
    if (digitalRead(pin) == LOW) {
      while (digitalRead(pin) == LOW) {}
      return true;
    }
  }
  return false;
}

void loadAlarm() {
  byte h = EEPROM.read(EE_HOUR);
  byte m = EEPROM.read(EE_MINUTE);
  byte e = EEPROM.read(EE_ON);
  if (h < 24) alarmHour = h;             // a blank EEPROM reads 255, so the defaults stay
  if (m < 60) alarmMinute = m;
  if (e <= 1) alarmOn = (e == 1);
}

void saveAlarm() {
  EEPROM.write(EE_HOUR, alarmHour);
  EEPROM.write(EE_MINUTE, alarmMinute);
  EEPROM.write(EE_ON, alarmOn ? 1 : 0);
}

void printTwo(int v) {
  if (v < 10) lcd.print('0');
  lcd.print(v);
}

void showScreen(DateTime now) {
  lcd.clear();
  lcd.setCursor(0, 0);
  if (ringing) {
    lcd.print("WAKE UP ");
    printTwo(now.hour());
    lcd.print(':');
    printTwo(now.minute());
    lcd.setCursor(0, 1);
    lcd.print("SET stop UP snz");
  } else if (screen == 0) {
    printTwo(now.hour());
    lcd.print(':');
    printTwo(now.minute());
    lcd.print(':');
    printTwo(now.second());
    lcd.setCursor(0, 1);
    lcd.print("alarm ");
    printTwo(alarmHour);
    lcd.print(':');
    printTwo(alarmMinute);
    lcd.print(alarmOn ? " on" : " off");
  } else if (screen == 1) {
    lcd.print("alarm hour");
    lcd.setCursor(0, 1);
    printTwo(alarmHour);
    lcd.print("   UP +1");
  } else if (screen == 2) {
    lcd.print("alarm minute");
    lcd.setCursor(0, 1);
    printTwo(alarmMinute);
    lcd.print("   UP +5");
  } else {
    lcd.print("alarm on / off");
    lcd.setCursor(0, 1);
    lcd.print(alarmOn ? "ON " : "OFF");
    lcd.print("   UP toggle");
  }
}

void setup() {
  Serial.begin(9600);
  mySerial.begin(9600);
  pinMode(SET_BUTTON, INPUT_PULLUP);
  pinMode(UP_BUTTON, INPUT_PULLUP);
  lcd.begin(16, 2);
  Wire.begin();
  if (!rtc.begin()) {
    lcd.print("No DS1307");
    while (true) {}
  }
  if (!rtc.isrunning()) rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  loadAlarm();
  if (!player.begin(mySerial)) {
    lcd.print("No DFPlayer");
    while (true) {}
  }
  player.volume(20);                     // 0 to 30
  lcd.print("Alarm clock");
  delay(800);
}

void loop() {
  if (pressed(SET_BUTTON)) {
    if (ringing) {
      ringing = false;
      player.pause();
    } else {
      screen = (screen + 1) % 4;
    }
  }
  if (pressed(UP_BUTTON)) {
    if (ringing) {
      ringing = false;
      player.pause();
      snoozeUntil = millis() + 5UL * 60000UL;
    } else if (screen == 1) {
      alarmHour = (alarmHour + 1) % 24;
      saveAlarm();
    } else if (screen == 2) {
      alarmMinute = (alarmMinute + 5) % 60;
      saveAlarm();
    } else if (screen == 3) {
      alarmOn = !alarmOn;
      saveAlarm();
    }
  }

  DateTime now = rtc.now();
  int key = now.hour() * 60 + now.minute();
  bool dueNow = alarmOn && key == alarmHour * 60 + alarmMinute && key != lastRingKey;
  bool snoozeDone = snoozeUntil != 0 && millis() >= snoozeUntil;
  if (!ringing && (dueNow || snoozeDone)) {
    ringing = true;
    snoozeUntil = 0;
    lastRingKey = key;
    player.playFolder(1, 1);             // folder 01, file 001.mp3
    Serial.println("alarm: ringing");
  }

  showScreen(now);
  Serial.print(now.timestamp());
  Serial.println(ringing ? " ringing" : "");
  delay(300);
}
