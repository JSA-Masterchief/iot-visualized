// Rock, paper, scissors against the Uno.
// Wiring: buttons one leg each to D2 (rock), D3 (paper), D4 (scissors),
//         diagonal leg to GND_1 (INPUT_PULLUP, press reads LOW)
//         LCD (I2C, 0x27) VCC -> 5V, GND -> GND_2, SDA -> SDA, SCL -> SCL

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const int ROCK = 0;
const int PAPER = 1;
const int SCISSORS = 2;
const char* NAMES[3] = {"Rock", "Paper", "Scissors"};
const int BUTTON_PIN[3] = {2, 3, 4};
const unsigned long DEBOUNCE_MS = 30;
const unsigned long RESULT_SHOW_MS = 1500;

LiquidCrystal_I2C lcd(0x27, 16, 2);

bool lastRaw[3];
bool stableState[3];
unsigned long changedAt[3];
int playerWins = 0;
int cpuWins = 0;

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

// Print text and pad the rest of the line with spaces so old text disappears.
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

void showScore() {
  char line[17];
  snprintf(line, sizeof(line), "Score %d - %d", playerWins, cpuWins);
  printLine(1, line);
}

void playRound(int you) {
  randomSeed(micros());
  int cpu = random(3);

  char line[17];
  snprintf(line, sizeof(line), "You: %s", NAMES[you]);
  printLine(0, line);
  snprintf(line, sizeof(line), "CPU: %s", NAMES[cpu]);
  printLine(1, line);
  delay(RESULT_SHOW_MS);

  // (you - cpu) mod 3 is 0 for a draw, 1 when you win (rock beats scissors, paper beats rock, scissors beat paper).
  int diff = (you - cpu + 3) % 3;
  if (diff == 0) {
    printLine(0, "Draw!");
  } else if (diff == 1) {
    printLine(0, "You win!");
    playerWins++;
  } else {
    printLine(0, "CPU wins!");
    cpuWins++;
  }
  showScore();
  delay(RESULT_SHOW_MS);
  printLine(0, "Press to play");
  showScore();
}

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(BUTTON_PIN[i], INPUT_PULLUP);
  }
  lcd.init();
  lcd.backlight();
  printLine(0, "Rock, paper,");
  printLine(1, "scissors?");
  delay(1500);
  printLine(0, "Press to play");
  showScore();
}

void loop() {
  for (int i = 0; i < 3; i++) {
    if (pressedEdge(i)) {
      playRound(i);
      break;
    }
  }
}
