// Tea timer with three presets (3, 4 or 5 minutes).
// Wiring: buttons one leg each to D2 (3 min), D3 (4 min), D4 (5 min), diagonal leg to GND_1
//         (INPUT_PULLUP, press reads LOW)
//         LCD (I2C, 0x27) VCC -> 5V, GND -> GND_2, SDA -> SDA, SCL -> SCL
//         passive buzzer + -> D8, - -> GND_2
//         ready LED anode through 220 Ohm -> D9, cathode -> GND_2

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const int BUTTON_PIN[3] = {2, 3, 4};
const unsigned long PRESET_MS[3] = {180000UL, 240000UL, 300000UL};
const int PRESET_MIN[3] = {3, 4, 5};
const int BUZZER_PIN = 8;
const int READY_LED = 9;
const unsigned long DEBOUNCE_MS = 30;
const unsigned long READY_BEEP_MS = 1500;

enum TeaState { TEA_IDLE, TEA_RUNNING, TEA_DONE };
TeaState teaState = TEA_IDLE;

LiquidCrystal_I2C lcd(0x27, 16, 2);

bool lastRaw[3];
bool stableState[3];
unsigned long changedAt[3];
unsigned long endAt = 0;
unsigned long lastBeep = 0;
bool ledOn = false;
int shownSecs = -1;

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

void printLine(int row, const char* text) {
  lcd.setCursor(0, row);
  int len = 0;
  for (; text[len] != '\0'; len++) {
    lcd.print(text[len]);
  }
  for (int i = len; i < 16; i++) {
    lcd.print(' ');
  }
}

void showIdle() {
  shownSecs = -1;
  printLine(0, "Tea timer");
  printLine(1, "3=3m 4=4m 5=5m");
}

void showRunning(unsigned long remainingMs) {
  // Round up, so the display reads 0:01 until the very end.
  int secs = (int)((remainingMs + 999) / 1000);
  if (secs == shownSecs) {
    return;
  }
  shownSecs = secs;
  char line[17];
  snprintf(line, sizeof(line), "Steeping %d:%02d", secs / 60, secs % 60);
  printLine(0, line);
  printLine(1, "press to stop");
}

void startTimer(int preset) {
  endAt = millis() + PRESET_MS[preset];
  teaState = TEA_RUNNING;
  char line[17];
  snprintf(line, sizeof(line), "Brew %d minutes", PRESET_MIN[preset]);
  printLine(0, line);
  printLine(1, "started");
  delay(600);
  shownSecs = -1;
}

void stopTimer() {
  noTone(BUZZER_PIN);
  digitalWrite(READY_LED, LOW);
  ledOn = false;
  teaState = TEA_IDLE;
  showIdle();
}

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(BUTTON_PIN[i], INPUT_PULLUP);
  }
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(READY_LED, OUTPUT);
  lcd.init();
  lcd.backlight();
  showIdle();
}

void loop() {
  unsigned long now = millis();

  // Button presses depend on the state.
  for (int i = 0; i < 3; i++) {
    if (!pressedEdge(i)) {
      continue;
    }
    if (teaState == TEA_IDLE) {
      startTimer(i);
    } else {
      stopTimer();   // any press while steeping or after the ready alarm
    }
    break;
  }

  if (teaState == TEA_RUNNING) {
    if (now >= endAt) {
      teaState = TEA_DONE;
      lastBeep = 0;
      printLine(0, "Tea is ready!");
      printLine(1, "press to reset");
    } else {
      showRunning(endAt - now);
    }
  } else if (teaState == TEA_DONE) {
    if (now - lastBeep >= READY_BEEP_MS) {
      lastBeep = now;
      tone(BUZZER_PIN, 1800, 250);
      ledOn = !ledOn;
      digitalWrite(READY_LED, ledOn ? HIGH : LOW);
    }
  }
}
