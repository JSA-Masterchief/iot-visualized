// Medication timer on the Pico. DS3231, NeoKey 1x4 (address 0x30) and the OLED
// share I2C0 (SDA GP4, SCL GP5). Buzzer on GP15, taken LED on GP16.
// NeoKey key 1 confirms a dose, key 2 snoozes for 10 minutes.
#include <Wire.h>
#include <RTClib.h>
#include "Adafruit_NeoKey_1x4.h"
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int BUZZER_PIN = 15;
const int TAKEN_LED = 16;
const uint8_t DOSE_HOURS[3] = {8, 14, 20};
const unsigned long SNOOZE_MS = 600000UL;   // 10 minutes
const unsigned long ALERT_MS = 300000UL;    // beep for 5 minutes, then wait for the next dose

RTC_DS3231 rtc;
Adafruit_NeoKey_1x4 neokey;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

bool alerting = false;
unsigned long alertStart = 0;
unsigned long snoozeUntil = 0;
int lastDoseIndex = -1;
int lastDay = -1;
uint8_t lastKeys = 0;

int nextDoseIndex(DateTime now) {
  for (int i = 0; i < 3; i++) {
    if (now.hour() < DOSE_HOURS[i]) return i;
  }
  return 0;   // tomorrow's first dose
}

void showNext(DateTime now) {
  int i = nextDoseIndex(now);
  char line[24];
  snprintf(line, sizeof(line), "Next dose %02d:00", DOSE_HOURS[i]);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.print(now.timestamp(DateTime::TIMESTAMP_TIME));
  display.setCursor(0, 12);
  if (alerting) display.print("TAKE YOUR DOSE NOW");
  else display.print(line);
  display.setCursor(0, 23);
  display.print("1 = taken  2 = snooze");
  display.display();
}

void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(TAKEN_LED, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(TAKEN_LED, LOW);

  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);
  }
  if (!neokey.begin(0x30)) {
    Serial.println("No NeoKey at 0x30. Check GP4, GP5, 3V3 and GND.");
    while (true) delay(1000);
  }
  if (!rtc.begin()) {
    Serial.println("No DS3231 found.");
    while (true) delay(1000);
  }
  if (rtc.lostPower()) rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
}

void loop() {
  DateTime now = rtc.now();
  unsigned long ms = millis();

  if (now.day() != lastDay) {    // new day: the doses can fire again
    lastDay = now.day();
    lastDoseIndex = -1;
  }

  // Start an alert when a dose time begins.
  for (int i = 0; i < 3; i++) {
    if (now.hour() == DOSE_HOURS[i] && now.minute() == 0 && lastDoseIndex != i) {
      lastDoseIndex = i;
      alerting = true;
      alertStart = ms;
      snoozeUntil = 0;
      digitalWrite(TAKEN_LED, HIGH);
    }
  }

  // Snooze ends: alert again.
  if (!alerting && snoozeUntil != 0 && ms >= snoozeUntil) {
    alerting = true;
    alertStart = ms;
    snoozeUntil = 0;
    digitalWrite(TAKEN_LED, HIGH);
  }

  // Keys: the NeoKey reports pressed keys as bits, bit 0 = key 1.
  uint8_t keys = neokey.read();
  uint8_t pressed = keys & ~lastKeys;
  lastKeys = keys;
  if (pressed & 0x01) {                  // key 1: dose taken
    alerting = false;
    snoozeUntil = 0;
    digitalWrite(TAKEN_LED, LOW);
  }
  if ((pressed & 0x02) && alerting) {    // key 2: snooze
    alerting = false;
    snoozeUntil = ms + SNOOZE_MS;
    digitalWrite(TAKEN_LED, LOW);
  }

  // Alert timeout: stop beeping, but keep the LED on until the dose is taken.
  if (alerting && ms - alertStart > ALERT_MS) {
    alerting = false;
    digitalWrite(BUZZER_PIN, LOW);
  }
  if (alerting) {
    digitalWrite(BUZZER_PIN, (ms / 400) % 2 ? HIGH : LOW);
  } else {
    digitalWrite(BUZZER_PIN, LOW);
  }

  showNext(now);
  delay(50);
}
