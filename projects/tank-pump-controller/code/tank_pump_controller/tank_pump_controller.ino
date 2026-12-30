// Tank pump controller: HC-SR04 level, relay pump with hysteresis, EEPROM limits, dry-run fault.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot
//         HC-SR04 VCC -> 5V, GND -> GND_1, TRIG -> D6, ECHO -> D7    (D6 is a sonar pin here, the LCD's D6 is on pin 3)
//         relay VCC -> 5V, GND -> GND_2, D -> D10
//         fault LED anode -> D13 through 220 Ohm, cathode -> GND_2
//         SET button leg 1a -> D8, UP button leg 1a -> D9, diagonal legs 2b -> GND_1
// Libraries: "LiquidCrystal"  (EEPROM ships with the IDE)

#include <LiquidCrystal.h>
#include <EEPROM.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

const int TRIG_PIN = 6;
const int ECHO_PIN = 7;
const int PUMP_PIN = 10;
const int FAULT_PIN = 13;
const int SET_BUTTON = 8;
const int UP_BUTTON = 9;
const float EMPTY_CM = 40.0;             // sensor-to-water distance when the tank is empty; measure yours
const float FULL_CM = 5.0;               // sensor-to-water distance when the tank is full
const unsigned long DRY_RUN_MS = 60000;  // pump this long without a rise is a fault
const float DRY_RISE_PCT = 5.0;
const int EE_LOW = 0;
const int EE_HIGH = 1;
int lowPct = 30;
int highPct = 90;

int screen = 0;                          // 0 status, 1 low limit, 2 high limit
bool pumping = false;
bool fault = false;
unsigned long pumpStart = 0;
float levelAtStart = 0.0;
float level = 0.0;

float distanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long us = pulseIn(ECHO_PIN, HIGH, 30000);
  if (us == 0) return EMPTY_CM;          // no echo: treat as empty
  return us / 58.0;
}

float levelPercent(float cm) {
  float pct = (EMPTY_CM - cm) / (EMPTY_CM - FULL_CM) * 100.0;
  return constrain(pct, 0.0, 100.0);
}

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

void loadLimits() {
  int lo = EEPROM.read(EE_LOW);
  int hi = EEPROM.read(EE_HIGH);
  if (lo >= 0 && lo <= 90) lowPct = lo;     // a blank EEPROM reads 255, so the defaults stay
  if (hi > lowPct + 5 && hi <= 100) highPct = hi;
}

void updatePump() {
  unsigned long now = millis();
  if (fault) {
    pumping = false;
  } else if (!pumping) {
    if (level < lowPct) {
      pumping = true;
      pumpStart = now;
      levelAtStart = level;
    }
  } else {
    if (level >= highPct) {
      pumping = false;
    } else if (now - pumpStart > DRY_RUN_MS) {
      if (level < levelAtStart + DRY_RISE_PCT) {
        fault = true;                    // ran dry, or the pump is not moving water
        pumping = false;
      } else {
        pumpStart = now;                 // the level rose: start a new window
        levelAtStart = level;
      }
    }
  }
  digitalWrite(PUMP_PIN, pumping ? HIGH : LOW);
}

void showScreen() {
  lcd.clear();
  lcd.setCursor(0, 0);
  if (screen == 0) {
    lcd.print("level ");
    lcd.print((int)level);
    lcd.print("% ");
    lcd.print(fault ? "FAULT" : (pumping ? "PUMP" : "idle"));
    lcd.setCursor(0, 1);
    lcd.print("start<");
    lcd.print(lowPct);
    lcd.print(" stop>");
    lcd.print(highPct);
  } else if (screen == 1) {
    lcd.print("pump starts at");
    lcd.setCursor(0, 1);
    lcd.print(lowPct);
    lcd.print("% (UP +5)");
  } else {
    lcd.print("pump stops at");
    lcd.setCursor(0, 1);
    lcd.print(highPct);
    lcd.print("% (UP +5)");
  }
}

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(PUMP_PIN, OUTPUT);
  pinMode(FAULT_PIN, OUTPUT);
  pinMode(SET_BUTTON, INPUT_PULLUP);
  pinMode(UP_BUTTON, INPUT_PULLUP);
  lcd.begin(16, 2);
  loadLimits();
  lcd.print("Tank pump");
  delay(800);
}

void loop() {
  if (pressed(SET_BUTTON)) {
    if (screen == 0 && fault) {
      fault = false;                     // acknowledge the fault once the tank is refilled
    } else {
      screen = (screen + 1) % 3;
    }
  }
  if (pressed(UP_BUTTON)) {
    if (screen == 1) {
      lowPct = (lowPct >= 80) ? 10 : lowPct + 5;
      if (highPct <= lowPct + 5) highPct = lowPct + 10;
      EEPROM.write(EE_LOW, lowPct);
      EEPROM.write(EE_HIGH, highPct);
    } else if (screen == 2) {
      highPct = (highPct >= 100) ? lowPct + 10 : highPct + 5;
      EEPROM.write(EE_HIGH, highPct);
    }
  }

  level = levelPercent(distanceCm());
  updatePump();
  digitalWrite(FAULT_PIN, fault ? (millis() / 300) % 2 : LOW);
  showScreen();

  Serial.print("level ");
  Serial.print(level, 1);
  Serial.print(" pump ");
  Serial.print(pumping);
  Serial.print(" fault ");
  Serial.println(fault);
  delay(200);
}
