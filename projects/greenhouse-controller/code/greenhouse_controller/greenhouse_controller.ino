// Greenhouse controller: soil-driven pump, temperature-driven fan, LDR logging, and a menu with EEPROM-saved limits.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot to 5V/GND_2 and V0
//         SHT31 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA
//         soil probe VCC -> 5V, GND -> GND_1, SIG -> A0 (higher reads wetter)
//         LDR L1 -> 5V, L2 -> A1, 10 kOhm from L2 to GND_1
//         pump relay VCC -> 5V, GND -> GND_2, D -> D7
//         fan relay VCC -> 5V, GND -> GND_2, D -> D8
//         MENU button 1a -> D6, SET button 1a -> D9, diagonal legs 2b -> GND_1
// Libraries: "Adafruit SHT31 Library", "LiquidCrystal"  (Wire and EEPROM ship with the IDE)

#include <Wire.h>
#include <Adafruit_SHT31.h>
#include <LiquidCrystal.h>
#include <EEPROM.h>

Adafruit_SHT31 sht = Adafruit_SHT31();
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

const int SOIL_PIN = A0;
const int LIGHT_PIN = A1;
const int PUMP_PIN = 7;
const int FAN_PIN = 8;
const int MENU_BUTTON = 6;
const int SET_BUTTON = 9;

const int EE_DRY = 0;                    // int: soil readings below this are dry
const int EE_FAN = 2;                    // int: the fan starts above this many degrees C
int dryLevel = 400;
int fanOn = 28;

const unsigned long PUMP_RUN_MS = 8000;
const unsigned long PUMP_COOLDOWN_MS = 60000;
bool pumping = false;
unsigned long pumpStart = 0;
unsigned long cooldownUntil = 0;
bool fanRunning = false;

int screen = 0;                          // 0 readings, 1 dry limit, 2 fan temperature
float tC = 0.0;
float rh = 0.0;
unsigned long lastSht = 0;
unsigned long lastDraw = 0;

bool pressed(int pin) {
  if (digitalRead(pin) == LOW) {
    delay(30);                           // debounce
    if (digitalRead(pin) == LOW) {
      while (digitalRead(pin) == LOW) {} // wait for release
      return true;
    }
  }
  return false;
}

void loadSettings() {
  int d, f;
  EEPROM.get(EE_DRY, d);
  EEPROM.get(EE_FAN, f);
  if (d >= 0 && d <= 1023) dryLevel = d;     // a blank EEPROM reads -1, so the defaults stay
  if (f >= 10 && f <= 40) fanOn = f;
}

void updatePump(int soil) {
  unsigned long now = millis();
  if (pumping) {
    if (now - pumpStart >= PUMP_RUN_MS) {
      pumping = false;
      cooldownUntil = now + PUMP_COOLDOWN_MS;
    }
  } else if (soil < dryLevel && now >= cooldownUntil) {
    pumping = true;
    pumpStart = now;
  }
  digitalWrite(PUMP_PIN, pumping ? HIGH : LOW);
}

void updateFan() {
  if (tC > fanOn) fanRunning = true;
  else if (tC < fanOn - 1.0) fanRunning = false;   // 1 degree of hysteresis
  digitalWrite(FAN_PIN, fanRunning ? HIGH : LOW);
}

void drawScreen(int soil, int light) {
  lcd.clear();
  lcd.setCursor(0, 0);
  if (screen == 0) {
    lcd.print("T");
    lcd.print(tC, 1);
    lcd.print(" H");
    lcd.print((int)rh);
    lcd.print("% L");
    lcd.print(light);
    lcd.setCursor(0, 1);
    lcd.print("soil ");
    lcd.print(soil);
    lcd.print(pumping ? " PUMP" : "");
  } else if (screen == 1) {
    lcd.print("Dry below");
    lcd.setCursor(0, 1);
    lcd.print(dryLevel);
    lcd.print("  (SET +10)");
  } else {
    lcd.print("Fan on above");
    lcd.setCursor(0, 1);
    lcd.print(fanOn);
    lcd.print(" C  (SET +1)");
  }
}

void setup() {
  Serial.begin(9600);
  pinMode(PUMP_PIN, OUTPUT);
  pinMode(FAN_PIN, OUTPUT);
  pinMode(MENU_BUTTON, INPUT_PULLUP);
  pinMode(SET_BUTTON, INPUT_PULLUP);
  lcd.begin(16, 2);
  if (!sht.begin(0x44)) {
    lcd.print("No SHT31");
    while (true) {}
  }
  loadSettings();
  lcd.print("Greenhouse");
  delay(800);
}

void loop() {
  if (pressed(MENU_BUTTON)) {
    screen = (screen + 1) % 3;
  }
  if (pressed(SET_BUTTON)) {
    if (screen == 1) {
      dryLevel += 10;
      if (dryLevel > 1000) dryLevel = 100;
      EEPROM.put(EE_DRY, dryLevel);
    } else if (screen == 2) {
      fanOn += 1;
      if (fanOn > 35) fanOn = 20;
      EEPROM.put(EE_FAN, fanOn);
    }
  }

  if (millis() - lastSht >= 2000) {     // the SHT31 is read every 2 seconds
    lastSht = millis();
    float t = sht.readTemperature();
    float h = sht.readHumidity();
    if (!isnan(t) && !isnan(h)) {
      tC = t;
      rh = h;
    }
  }

  int soil = analogRead(SOIL_PIN);
  int light = analogRead(LIGHT_PIN);
  updatePump(soil);
  updateFan();

  if (millis() - lastDraw >= 500) {
    lastDraw = millis();
    drawScreen(soil, light);
  }

  Serial.print("soil ");
  Serial.print(soil);
  Serial.print(" light ");
  Serial.print(light);
  Serial.print(" T ");
  Serial.print(tC, 1);
  Serial.print(" RH ");
  Serial.print(rh, 0);
  Serial.print(" pump ");
  Serial.print(pumping);
  Serial.print(" fan ");
  Serial.println(fanRunning);
  delay(100);
}
