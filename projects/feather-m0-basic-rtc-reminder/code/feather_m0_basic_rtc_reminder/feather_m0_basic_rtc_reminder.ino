// Daily reminder on the Adafruit Feather M0 Basic with a DS3231 clock.
// At REMINDER_HOUR:REMINDER_MINUTE the LED on D10 lights and the passive
// buzzer on D11 chimes until the acknowledge button on D6 is pressed.
#include <Wire.h>
#include <RTClib.h>

const int LED_PIN = 10;
const int BUZZER_PIN = 11;
const int ACK_PIN = 6;
const int REMINDER_HOUR = 18;
const int REMINDER_MINUTE = 30;

RTC_DS3231 rtc;
bool reminding = false;
bool doneToday = false;
int lastDay = -1;
bool lastAck = HIGH;
unsigned long lastChime = 0;
unsigned long lastPrint = 0;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(ACK_PIN, INPUT_PULLUP);

  if (!rtc.begin()) {
    Serial.println("DS3231 not found");
    while (true) {}
  }
  if (rtc.lostPower()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
    Serial.println("clock set from compile time");
  }
}

void loop() {
  DateTime now = rtc.now();

  if (now.day() != lastDay) {          // a new day clears yesterday's reminder
    lastDay = now.day();
    doneToday = false;
    reminding = false;
  }

  if (!doneToday && !reminding &&
      now.hour() == REMINDER_HOUR && now.minute() == REMINDER_MINUTE) {
    reminding = true;
  }

  bool ack = digitalRead(ACK_PIN);
  if (ack == LOW && lastAck == HIGH && reminding) {
    reminding = false;
    doneToday = true;
    digitalWrite(LED_PIN, LOW);
    noTone(BUZZER_PIN);
    Serial.println("reminder acknowledged");
    delay(30);
  }
  lastAck = ack;

  if (reminding) {
    digitalWrite(LED_PIN, HIGH);
    if (millis() - lastChime >= 1500) {
      lastChime = millis();
      tone(BUZZER_PIN, 1800, 300);
    }
  }

  if (millis() - lastPrint >= 10000) {
    lastPrint = millis();
    Serial.print(now.hour());
    Serial.print(":");
    Serial.print(now.minute());
    Serial.print(":");
    Serial.println(now.second());
  }
  delay(50);
}
