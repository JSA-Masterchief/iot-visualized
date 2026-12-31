// Network clock on the built-in 12 x 8 LED matrix. The board gets UTC from an NTP server,
// adds TZ_HOURS, and shows minutes (or hours with the button on D2) as digits.
// The bottom row fills as the seconds go by. The LED on D3 blinks once a second.
#include <WiFiS3.h>
#include <WiFiUDP.h>
#include <string.h>
#include "Arduino_LED_Matrix.h"

const char WIFI_SSID[] = "YOUR_NETWORK";
const char WIFI_PASS[] = "YOUR_PASSWORD";
const int TZ_HOURS = 0;
const unsigned long RESYNC_MS = 600000UL;   // every 10 minutes
const byte BTN = 2;
const byte BLINK_LED = 3;

ArduinoLEDMatrix matrix;
WiFiUDP udp;
unsigned long epochAtSync = 0;
unsigned long syncedAt = 0;
unsigned long lastSync = 0;
bool synced = false;
bool showHours = false;
int lastBtn = HIGH;
int lastSecond = -1;
uint8_t frame[8][12];

// 3x5 digit font: each row is 3 bits, leftmost bit first.
const byte FONT[10][5] = {
  {0b111, 0b101, 0b101, 0b101, 0b111}, {0b010, 0b110, 0b010, 0b010, 0b111},
  {0b111, 0b001, 0b111, 0b100, 0b111}, {0b111, 0b001, 0b111, 0b001, 0b111},
  {0b101, 0b101, 0b111, 0b001, 0b001}, {0b111, 0b100, 0b111, 0b001, 0b111},
  {0b111, 0b100, 0b111, 0b101, 0b111}, {0b111, 0b001, 0b001, 0b001, 0b001},
  {0b111, 0b101, 0b111, 0b101, 0b111}, {0b111, 0b101, 0b111, 0b001, 0b111},
};

bool syncTime() {
  byte packet[48] = {0};
  packet[0] = 0b11100011;                       // LI, version 4, client mode
  udp.begin(2390);
  udp.beginPacket("pool.ntp.org", 123);
  udp.write(packet, 48);
  udp.endPacket();
  unsigned long start = millis();
  while (millis() - start < 3000) {
    if (udp.parsePacket() >= 48) {
      udp.read(packet, 48);
      unsigned long secs1900 = ((unsigned long)packet[40] << 24) | ((unsigned long)packet[41] << 16) |
                               ((unsigned long)packet[42] << 8) | packet[43];
      epochAtSync = secs1900 - 2208988800UL;    // NTP counts from 1900, Unix from 1970
      syncedAt = millis();
      udp.stop();
      return true;
    }
    delay(20);
  }
  udp.stop();
  return false;
}

void drawDigit(byte digit, byte x0) {
  for (byte r = 0; r < 5; r++) {
    for (byte c = 0; c < 3; c++) {
      if (FONT[digit][r] & (1 << (2 - c))) frame[r + 1][x0 + c] = 1;
    }
  }
}

void drawTime() {
  if (!synced) {
    for (byte c = 0; c < 12; c++) frame[3][c] = 1;   // dashes: waiting for NTP
    return;
  }
  unsigned long t = epochAtSync + (millis() - syncedAt) / 1000 + TZ_HOURS * 3600L;
  int hh = (t % 86400UL) / 3600;
  int mm = (t % 3600UL) / 60;
  int ss = t % 60;
  int value = showHours ? hh : mm;
  drawDigit(value / 10, 2);
  drawDigit(value % 10, 6);
  for (byte c = 0; c < ss * 12 / 60; c++) frame[7][c] = 1;   // seconds on the bottom row
  lastSecond = ss;
}

void render() {
  memset(frame, 0, sizeof(frame));
  drawTime();
  matrix.renderBitmap(frame, 8, 12);
}

void setup() {
  pinMode(BTN, INPUT_PULLUP);
  pinMode(BLINK_LED, OUTPUT);
  matrix.begin();
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  synced = syncTime();
  lastSync = millis();
}

void loop() {
  if (!synced || millis() - lastSync >= RESYNC_MS) {
    if (syncTime()) synced = true;
    lastSync = millis();
  }

  int b = digitalRead(BTN);
  if (lastBtn == HIGH && b == LOW) {
    showHours = !showHours;
    delay(200);
  }
  lastBtn = b;

  render();
  digitalWrite(BLINK_LED, (millis() / 500) % 2 ? HIGH : LOW);
  delay(200);
}
