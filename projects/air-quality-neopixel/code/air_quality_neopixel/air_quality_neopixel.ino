// Air quality monitor: SGP30 (TVOC, eCO2) and SHT31 (temperature, humidity). A NeoPixel shows the level; the buzzer alarms.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2 (see the LCD note), RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3
//         SGP30 VCC -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL
//         SHT31 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA
//         WS2812B VDD -> 5V, VSS -> GND_1, DIN -> D6
//         buzzer VCC -> 5V, GND -> GND_2, SIG -> D8
//         screen button leg 1a -> D7, diagonal leg 2b -> GND_1
// Libraries: "Adafruit SGP30 Sensor", "Adafruit SHT31 Library", "Adafruit NeoPixel", "LiquidCrystal"
// The LCD's D7 is on Uno pin 2 and the screen button is on Uno pin 7: they are different pins.

#include <Wire.h>
#include <Adafruit_SGP30.h>
#include <Adafruit_SHT31.h>
#include <Adafruit_NeoPixel.h>
#include <LiquidCrystal.h>

Adafruit_SGP30 sgp;
Adafruit_SHT31 sht = Adafruit_SHT31();
Adafruit_NeoPixel glow(1, 6, NEO_GRB + NEO_KHZ800);
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7 (the LCD's own D6 and D7 are pins 3 and 2)

const int ALARM_PIN = 8;
const int SCREEN_BUTTON = 7;
const unsigned long WARMUP_MS = 15000;
const int TVOC_AMBER = 220;              // ppb: starting values, not a safety standard
const int TVOC_RED = 660;
const int TVOC_ALARM = 1000;

int screen = 0;
float tC = 0.0;
float rh = 0.0;
unsigned long startedAt = 0;
unsigned long lastSht = 0;
unsigned long lastSgp = 0;
unsigned long lastAlarmToggle = 0;
bool alarmOn = false;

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

void setGlow(uint8_t r, uint8_t g, uint8_t b) {
  glow.setPixelColor(0, r, g, b);
  glow.show();
}

void setup() {
  Serial.begin(9600);
  pinMode(ALARM_PIN, OUTPUT);
  pinMode(SCREEN_BUTTON, INPUT_PULLUP);
  glow.begin();
  glow.setBrightness(60);
  setGlow(0, 0, 255);                    // blue while starting
  lcd.begin(16, 2);
  if (!sht.begin(0x44) || !sgp.begin()) {
    lcd.print("Sensor missing");
    while (true) {}
  }
  sgp.IAQinit();
  startedAt = millis();
  lcd.print("Warming up...");
}

void loop() {
  if (pressed(SCREEN_BUTTON)) screen = 1 - screen;

  if (millis() - lastSgp >= 1000) {      // the SGP30 needs IAQmeasure once a second
    lastSgp = millis();
    sgp.IAQmeasure();
  }
  if (millis() - lastSht >= 2000) {
    lastSht = millis();
    float t = sht.readTemperature();
    float h = sht.readHumidity();
    if (!isnan(t) && !isnan(h)) {
      tC = t;
      rh = h;
    }
  }

  bool warm = millis() - startedAt >= WARMUP_MS;
  int tvoc = sgp.TVOC;
  if (!warm) {
    setGlow(0, 0, 255);
  } else if (tvoc >= TVOC_RED) {
    setGlow(255, 0, 0);
  } else if (tvoc >= TVOC_AMBER) {
    setGlow(255, 120, 0);
  } else {
    setGlow(0, 255, 0);
  }

  alarmOn = warm && tvoc >= TVOC_ALARM;
  if (alarmOn) {
    if (millis() - lastAlarmToggle >= 500) {
      lastAlarmToggle = millis();
      digitalWrite(ALARM_PIN, !digitalRead(ALARM_PIN));
    }
  } else {
    digitalWrite(ALARM_PIN, LOW);
  }

  lcd.clear();
  lcd.setCursor(0, 0);
  if (!warm) {
    lcd.print("Warming up ");
    lcd.print((WARMUP_MS - (millis() - startedAt)) / 1000);
    lcd.print("s");
  } else if (screen == 0) {
    lcd.print("T");
    lcd.print(tC, 1);
    lcd.print(" H");
    lcd.print((int)rh);
    lcd.print("%");
    lcd.setCursor(0, 1);
    lcd.print("TVOC ");
    lcd.print(tvoc);
    lcd.print(" ppb");
  } else {
    lcd.print("eCO2 ");
    lcd.print(sgp.eCO2);
    lcd.print(" ppm");
    lcd.setCursor(0, 1);
    lcd.print(alarmOn ? "ALARM: air!" : "air ok");
  }

  Serial.print("TVOC ");
  Serial.print(tvoc);
  Serial.print(" eCO2 ");
  Serial.print(sgp.eCO2);
  Serial.print(" T ");
  Serial.print(tC, 1);
  Serial.print(" RH ");
  Serial.println(rh, 0);
  delay(500);
}
