// Lights Out with four lights in a row.
// Wiring: buttons one leg each to D2..D5, diagonal leg to GND_1 (INPUT_PULLUP, press reads LOW)
//         LEDs anode through 220 Ohm to D8..D11, cathode to GND_2
//         LCD (I2C, 0x27) VCC -> 5V, GND -> GND_2, SDA -> SDA, SCL -> SCL
// Pressing button i flips light i and its neighbours. All lights off = solved.
// Hold all four buttons together for one second to start a new puzzle.

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const int LIGHTS = 4;
const int BUTTON_PIN[LIGHTS] = {2, 3, 4, 5};
const int LED_PIN[LIGHTS] = {8, 9, 10, 11};
const unsigned long DEBOUNCE_MS = 30;
const unsigned long RESTART_MS = 1000;
const unsigned long SOLVED_WAIT_MS = 3000;
const int SCRAMBLE_STEPS = 6;

LiquidCrystal_I2C lcd(0x27, 16, 2);

bool lit[LIGHTS];
bool stableState[LIGHTS];     // debounced: true while the button is held
bool lastRaw[LIGHTS];
unsigned long changedAt[LIGHTS];
int moves = 0;
bool solved = false;
unsigned long solvedAt = 0;
bool allHeld = false;
unsigned long allHeldSince = 0;

// Flip light i and its neighbours, without counting a move.
void applyPress(int i) {
  lit[i] = !lit[i];
  if (i > 0) {
    lit[i - 1] = !lit[i - 1];
  }
  if (i < LIGHTS - 1) {
    lit[i + 1] = !lit[i + 1];
  }
}

bool allOff() {
  for (int i = 0; i < LIGHTS; i++) {
    if (lit[i]) {
      return false;
    }
  }
  return true;
}

void drawLights() {
  for (int i = 0; i < LIGHTS; i++) {
    digitalWrite(LED_PIN[i], lit[i] ? HIGH : LOW);
  }
}

void showScreen() {
  lcd.setCursor(0, 0);
  if (solved) {
    lcd.print("Solved in ");
    lcd.print(moves);
    lcd.print("!      ");
    lcd.setCursor(0, 1);
    lcd.print("new puzzle soon ");
    return;
  }
  lcd.print("Moves: ");
  lcd.print(moves);
  lcd.print("        ");
  lcd.setCursor(0, 1);
  lcd.print("Lights: ");
  for (int i = 0; i < LIGHTS; i++) {
    lcd.print(lit[i] ? "1" : "0");
    lcd.print(" ");
  }
}

// A new puzzle: start from all off and press random buttons until some light is on.
void newPuzzle() {
  do {
    for (int i = 0; i < LIGHTS; i++) {
      lit[i] = false;
    }
    for (int k = 0; k < SCRAMBLE_STEPS; k++) {
      applyPress(random(LIGHTS));
    }
  } while (allOff());
  moves = 0;
  solved = false;
  drawLights();
  showScreen();
}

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

void setup() {
  for (int i = 0; i < LIGHTS; i++) {
    pinMode(BUTTON_PIN[i], INPUT_PULLUP);
    pinMode(LED_PIN[i], OUTPUT);
  }
  randomSeed(micros());
  lcd.init();
  lcd.backlight();
  newPuzzle();
}

void loop() {
  unsigned long now = millis();

  bool changed = false;
  for (int i = 0; i < LIGHTS; i++) {
    if (pressedEdge(i) && !solved) {
      applyPress(i);
      moves++;
      changed = true;
    }
  }

  // Holding every button for a second starts a new puzzle.
  bool everyone = true;
  for (int i = 0; i < LIGHTS; i++) {
    if (!stableState[i]) {
      everyone = false;
    }
  }
  if (everyone) {
    if (!allHeld) {
      allHeld = true;
      allHeldSince = now;
    } else if (now - allHeldSince >= RESTART_MS) {
      allHeld = false;
      newPuzzle();
      return;
    }
  } else {
    allHeld = false;
  }

  if (changed) {
    drawLights();
    if (allOff()) {
      solved = true;
      solvedAt = now;
    }
    showScreen();
  }

  if (solved && now - solvedAt >= SOLVED_WAIT_MS) {
    newPuzzle();
  }
}
