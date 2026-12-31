// Alarm clock on an ESP32 DevKitM-1 with a DS3231 RTC.
// DS3231 on the I2C bus (SDA GPIO21, SCL GPIO22), address 0x68.
// Button on GPIO13 (to GND), buzzer on GPIO25, LED on GPIO26.

#include <Wire.h>

const uint8_t DS3231_ADDR = 0x68;
const int BTN_PIN = 13;
const int BUZZ_PIN = 25;
const int LED_PIN = 26;
const int ALARM_HOUR = 7;
const int ALARM_MIN = 30;

struct DT { int y, mo, d, h, mi, s; };

bool ringing = false;
unsigned long ringStart = 0;
int snoozeMin = -1;               // minute of the day to ring again, -1 = none
bool lastBtn = HIGH;
int lastPrintSec = -1;

uint8_t bcd2dec(uint8_t b) { return (b >> 4) * 10 + (b & 0x0F); }
uint8_t dec2bcd(uint8_t d) { return ((d / 10) << 4) | (d % 10); }

bool readRtc(DT &t) {
  Wire.beginTransmission(DS3231_ADDR);
  Wire.write(0x00);
  if (Wire.endTransmission() != 0) return false;
  if (Wire.requestFrom(DS3231_ADDR, (uint8_t)7) != 7) return false;
  t.s = bcd2dec(Wire.read() & 0x7F);
  t.mi = bcd2dec(Wire.read());
  t.h = bcd2dec(Wire.read() & 0x3F);
  Wire.read();
  t.d = bcd2dec(Wire.read());
  t.mo = bcd2dec(Wire.read() & 0x1F);
  t.y = 2000 + bcd2dec(Wire.read());
  return true;
}

void writeRtc(const DT &t) {
  Wire.beginTransmission(DS3231_ADDR);
  Wire.write(0x00);
  Wire.write(dec2bcd(t.s));
  Wire.write(dec2bcd(t.mi));
  Wire.write(dec2bcd(t.h));
  Wire.write(dec2bcd(1));
  Wire.write(dec2bcd(t.d));
  Wire.write(dec2bcd(t.mo));
  Wire.write(dec2bcd(t.y - 2000));
  Wire.endTransmission();
}

DT compileTime() {
  const char *months = "JanFebMarAprMayJunJulAugSepOctNovDec";
  char m[4];
  int d = 1, y = 2026, h = 0, mi = 0, s = 0;
  sscanf(__DATE__, "%3s %d %d", m, &d, &y);
  sscanf(__TIME__, "%d:%d:%d", &h, &mi, &s);
  int mo = (strstr(months, m) - months) / 3 + 1;
  DT t = {y, mo, d, h, mi, s};
  return t;
}

void setRinging(bool on) {
  ringing = on;
  digitalWrite(LED_PIN, on ? HIGH : LOW);
  if (on) {
    ringStart = millis();
    ledcWriteTone(BUZZ_PIN, 2000);
  } else {
    ledcWriteTone(BUZZ_PIN, 0);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(BUZZ_PIN, 2000, 8);
  ledcWriteTone(BUZZ_PIN, 0);
  Wire.begin(21, 22);

  if (digitalRead(BTN_PIN) == LOW) {
    writeRtc(compileTime());
    Serial.println("Clock set to compile time");
  }
}

void loop() {
  DT t;
  if (!readRtc(t)) {
    Serial.println("DS3231 not found");
    delay(1000);
    return;
  }
  int nowMin = t.h * 60 + t.mi;
  int alarmMin = ALARM_HOUR * 60 + ALARM_MIN;

  if (!ringing && t.s == 0) {
    if (nowMin == alarmMin || nowMin == snoozeMin) {
      setRinging(true);
      snoozeMin = -1;
    }
  }

  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW && ringing) {
    delay(30);
    bool firstMinute = millis() - ringStart < 60000;
    setRinging(false);
    if (firstMinute) {
      snoozeMin = (nowMin + 5) % (24 * 60);
      Serial.println("Snooze 5 minutes");
    } else {
      Serial.println("Alarm stopped");
    }
  }
  lastBtn = b;

  if (ringing && millis() - ringStart > 120000) setRinging(false);  // stop after 2 min

  if (t.s != lastPrintSec) {
    lastPrintSec = t.s;
    Serial.printf("%02d:%02d:%02d  alarm %02d:%02d\n", t.h, t.mi, t.s, ALARM_HOUR, ALARM_MIN);
  }
  delay(50);
}
