// Darkroom exposure timer: sets an exposure time and switches a relay on for it.
// Wiring: up button -> D2, down button -> D3, start button -> D4 (each other leg to GND_B1, INPUT_PULLUP)
//         LCD (I2C, 0x27) VCC -> 5V, GND -> GND_B2, SDA -> D20, SCL -> D21
//         passive buzzer + -> D8, - -> GND_B2
//         relay module VCC -> 5V, GND -> GND_B2, D -> D22, COM -> 5V, NO -> 220 Ohm -> test LED anode
//         test LED cathode -> GND_B2

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const int UP_PIN = 2;
const int DOWN_PIN = 3;
const int START_PIN = 4;
const int CHIME_PIN = 8;
const int RELAY_PIN = 22;
const int RELAY_ON = HIGH;                  // check the relay's active level and change if needed
const int RELAY_OFF = LOW;
const int CHIME_HZ = 2000;

const long STEP_MS = 500;                   // exposure changes in half-second steps
const long MIN_MS = 1000;
const long MAX_MS = 99000;
const unsigned long DEBOUNCE_MS = 30;
const unsigned long SHOW_EVERY_MS = 100;

enum Stage { STAGE_SET, STAGE_EXPOSING, STAGE_DONE };
Stage stage = STAGE_SET;
long exposureMs = 10000;
unsigned long exposeStart = 0;
unsigned long lastShow = 0;

LiquidCrystal_I2C lcd(0x27, 16, 2);

const int BUTTON_PIN[3] = {UP_PIN, DOWN_PIN, START_PIN};
bool lastRaw[3];
bool stableState[3];
unsigned long changedAt[3];

// True on the press edge of button i, after a debounce.
bool pressedEdge(int i) {
  bool raw = (digitalRead(BUTTON_PIN[i]) == LOW);
  unsigned long now = millis();
  if (raw != lastRaw[i]) {
    lastRaw[i] = raw;
    changedAt[i] = now;
  }
  if (now - changedAt[i] >= DEBOUNCE_MS && raw != stableState[i]) {
    stableState[i] = raw;
    return raw;
  }
  return false;
}

// Print milliseconds as seconds with one decimal place, without floating point.
void printSeconds(long ms) {
  if (ms < 0) {
    ms = 0;
  }
  lcd.print(ms / 1000);
  lcd.print(".");
  lcd.print((ms % 1000) / 100);
}

void showScreen(unsigned long now) {
  lcd.setCursor(0, 0);
  if (stage == STAGE_SET) {
    lcd.print("Exposure ");
    printSeconds(exposureMs);
    lcd.print(" s    ");
    lcd.setCursor(0, 1);
    lcd.print("up/dn set  START");
  } else if (stage == STAGE_EXPOSING) {
    long left = exposureMs - (long)(now - exposeStart);
    lcd.print("Exposing ");
    printSeconds(left);
    lcd.print(" s   ");
    lcd.setCursor(0, 1);
    lcd.print("START aborts    ");
  } else {
    lcd.print("Done!           ");
    lcd.setCursor(0, 1);
    lcd.print("START to reset  ");
  }
}

void chime() {
  for (int i = 0; i < 3; i++) {
    tone(CHIME_PIN, CHIME_HZ, 150);
    delay(220);
  }
}

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(BUTTON_PIN[i], INPUT_PULLUP);
  }
  pinMode(CHIME_PIN, OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, RELAY_OFF);
  lcd.init();
  lcd.backlight();
  showScreen(millis());
}

void loop() {
  unsigned long now = millis();
  bool upPressed = pressedEdge(0);
  bool downPressed = pressedEdge(1);
  bool startPressed = pressedEdge(2);

  if (stage == STAGE_SET) {
    if (upPressed && exposureMs < MAX_MS) {
      exposureMs += STEP_MS;
    }
    if (downPressed && exposureMs > MIN_MS) {
      exposureMs -= STEP_MS;
    }
    if (startPressed) {
      stage = STAGE_EXPOSING;
      exposeStart = now;
      digitalWrite(RELAY_PIN, RELAY_ON);
    }
  } else if (stage == STAGE_EXPOSING) {
    bool finished = (long)(now - exposeStart) >= exposureMs;
    if (finished || startPressed) {
      digitalWrite(RELAY_PIN, RELAY_OFF);
      stage = STAGE_DONE;
      chime();
    }
  } else {
    if (startPressed || upPressed || downPressed) {
      stage = STAGE_SET;
    }
  }

  if (now - lastShow >= SHOW_EVERY_MS) {
    lastShow = now;
    showScreen(now);
  }
}
