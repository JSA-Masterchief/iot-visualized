// Alarm clock on the WeAct Black Pill F411.
// A DS3231 keeps the time and an SSD1306 OLED (128 x 32) shows it.
// Mode button (PB12) cycles: clock, alarm hour, alarm minute.
// Up button (PB13) steps the value being set, and stops a ringing alarm.
// A passive buzzer on PB5 rings for 30 seconds at the alarm time.
#include <Wire.h>
#include <RTClib.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int MODE_BUTTON = PB12;
const int UP_BUTTON = PB13;
const int SIREN_PIN = PB5;
const unsigned long RING_MS = 30000;

RTC_DS3231 rtc;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

enum Mode { SHOW_CLOCK, SET_HOUR, SET_MINUTE };
Mode mode = SHOW_CLOCK;
int alarmHour = 7;
int alarmMinute = 0;
bool ringing = false;
unsigned long ringStart = 0;
unsigned long lastBeep = 0;
bool lastMode = HIGH;
bool lastUp = HIGH;

void drawScreen(DateTime now) {
  char line[24];
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);

  if (mode == SHOW_CLOCK) {
    display.setTextSize(2);
    display.setCursor(10, 0);
    snprintf(line, sizeof(line), "%02d:%02d:%02d", now.hour(), now.minute(), now.second());
    display.print(line);
    display.setTextSize(1);
    display.setCursor(0, 24);
    snprintf(line, sizeof(line), "alarm %02d:%02d %s", alarmHour, alarmMinute, ringing ? "RINGING" : "");
    display.print(line);
  } else {
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.print("SET ALARM");
    display.setTextSize(2);
    display.setCursor(10, 12);
    bool blinkOn = (millis() / 400) % 2 == 0;
    char hh[3], mm[3];
    snprintf(hh, sizeof(hh), "%02d", alarmHour);
    snprintf(mm, sizeof(mm), "%02d", alarmMinute);
    display.print(mode == SET_HOUR && !blinkOn ? "  " : hh);
    display.print(":");
    display.print(mode == SET_MINUTE && !blinkOn ? "  " : mm);
  }
  display.display();
}

void setup() {
  pinMode(MODE_BUTTON, INPUT_PULLUP);
  pinMode(UP_BUTTON, INPUT_PULLUP);
  pinMode(SIREN_PIN, OUTPUT);
  Wire.begin();

  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  if (!rtc.begin()) {
    display.clearDisplay();
    display.setCursor(0, 0);
    display.print("NO DS3231");
    display.display();
    while (true) {}
  }
  // set the clock from the compile time if the battery was lost
  // or if the mode button is held during reset
  if (rtc.lostPower() || digitalRead(MODE_BUTTON) == LOW) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  }
}

void loop() {
  bool modeBtn = digitalRead(MODE_BUTTON);
  if (modeBtn == LOW && lastMode == HIGH) {
    mode = (Mode)((mode + 1) % 3);
    delay(30);
  }
  lastMode = modeBtn;

  bool upBtn = digitalRead(UP_BUTTON);
  if (upBtn == LOW && lastUp == HIGH) {
    if (ringing) {
      ringing = false;
      noTone(SIREN_PIN);
    } else if (mode == SET_HOUR) {
      alarmHour = (alarmHour + 1) % 24;
    } else if (mode == SET_MINUTE) {
      alarmMinute = (alarmMinute + 5) % 60;
    }
    delay(30);
  }
  lastUp = upBtn;

  DateTime now = rtc.now();

  // fire once per alarm time, so stopping the alarm does not restart it
  static int firedKey = -1;
  int key = now.hour() * 60 + now.minute();
  if (!ringing && key == alarmHour * 60 + alarmMinute && now.second() == 0 && key != firedKey) {
    firedKey = key;
    ringing = true;
    ringStart = millis();
  }
  if (ringing) {
    if (millis() - ringStart >= RING_MS) {
      ringing = false;
      noTone(SIREN_PIN);
    } else if (millis() - lastBeep >= 1000) {
      lastBeep = millis();
      tone(SIREN_PIN, 2000, 400);
    }
  }

  drawScreen(now);
  delay(100);
}
