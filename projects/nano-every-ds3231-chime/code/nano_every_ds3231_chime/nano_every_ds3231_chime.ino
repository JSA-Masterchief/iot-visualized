// Hourly chime: the DS3231 rings the passive buzzer on D3 once per hour, as many times as the hour
// (12 for 0 or 12). Quiet hours stay silent. The LED on D2 flashes with each chime.
#include <Wire.h>
#include <RTClib.h>

RTC_DS3231 rtc;
const byte BUZZ_PIN = 3;
const byte LED_PIN = 2;
const int QUIET_START = 22;     // 22:00
const int QUIET_END = 7;        // 07:00
int lastChimeHour = -1;

bool isQuiet(int h) {
  if (QUIET_START > QUIET_END) return h >= QUIET_START || h < QUIET_END;
  return h >= QUIET_START && h < QUIET_END;
}

void chime(int count) {
  for (int i = 0; i < count; i++) {
    digitalWrite(LED_PIN, HIGH);
    tone(BUZZ_PIN, 1000, 180);
    delay(260);
    digitalWrite(LED_PIN, LOW);
    delay(140);
  }
  noTone(BUZZ_PIN);
}

void setup() {
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
  if (!rtc.begin()) {
    Serial.println("No clock found");
    while (true) delay(100);
  }
  // rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));   // uncomment once, upload, then comment out
}

void loop() {
  DateTime now = rtc.now();
  if (now.minute() == 0 && now.hour() != lastChimeHour) {
    lastChimeHour = now.hour();
    int count = now.hour() % 12;
    if (count == 0) count = 12;
    if (!isQuiet(now.hour())) {
      chime(count);
    } else {
      digitalWrite(LED_PIN, HIGH);
      delay(300);
      digitalWrite(LED_PIN, LOW);
    }
  }
  if (now.minute() != 0) lastChimeHour = -1;   // re-arm for the next hour
  delay(500);
}
