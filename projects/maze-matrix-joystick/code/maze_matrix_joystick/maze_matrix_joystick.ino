// Joystick maze on an 8x8 LED matrix.
// Wiring: joystick VCC -> 5V, GND -> GND_1, VRX -> A0, VRY -> A1 (SW unused)
//         matrix (HT16K33 backpack, 0x70) VCC -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL
//         LCD (I2C, 0x27) VCC -> 5V, GND -> GND_3, SDA -> SDA, SCL -> SCL
//         reset button one leg -> D4, diagonal leg -> GND_3 (INPUT_PULLUP, press reads LOW)
//         passive buzzer + -> D8, - -> GND_2

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>
#include <LiquidCrystal_I2C.h>

const int JOY_X = A0;
const int JOY_Y = A1;
const int RESET_PIN = 4;
const int BUZZER_PIN = 8;
const int MAZE_COUNT = 3;
const int MOVE_DELAY = 180;     // ms between steps while the stick is held
const int DEADZONE = 250;       // how far from the centre (512) counts as a push

// S = start, E = exit, # = wall, . = floor. Each maze is 8 columns by 8 rows.
const char* MAZES[MAZE_COUNT][8] = {
  { "S.#.....", ".##.###.", "....#...", "##.##.#.", "...#..#.", ".#...##.", ".#.#....", "...#.##E" },
  { "S..#....", ".#.#.##.", ".#...#..", ".####.#.", "......#.", "###.##..", "......#.", ".###...E" },
  { "S.......", "##.####.", "##.####.", "####....", "####.###", "####.###", "####...#", "######.E" }
};

Adafruit_8x8matrix matrix = Adafruit_8x8matrix();
LiquidCrystal_I2C lcd(0x27, 16, 2);

int current = 0;
int px = 0;
int py = 0;
int exitX = 7;
int exitY = 7;
int moves = 0;
bool solved = false;
bool blinkOn = true;
unsigned long startedAt = 0;
unsigned long lastMove = 0;
unsigned long lastBlink = 0;
unsigned long lastSecs = 999999;

bool wallAt(int x, int y) {
  return MAZES[current][y][x] == '#';
}

void drawBoard() {
  matrix.clear();
  for (int y = 0; y < 8; y++) {
    for (int x = 0; x < 8; x++) {
      if (wallAt(x, y)) {
        matrix.drawPixel(x, y, LED_ON);
      }
    }
  }
  if (blinkOn) {
    matrix.drawPixel(exitX, exitY, LED_ON);   // the exit blinks
  }
  matrix.drawPixel(px, py, LED_ON);           // the player is always lit
  matrix.writeDisplay();
}

void showStatus() {
  unsigned long secs = (millis() - startedAt) / 1000;
  lastSecs = secs;
  lcd.setCursor(0, 0);
  lcd.print("Maze ");
  lcd.print(current + 1);
  lcd.print("  moves ");
  lcd.print(moves);
  lcd.print("   ");
  lcd.setCursor(0, 1);
  lcd.print("time ");
  if (secs / 60 < 10) lcd.print("0");
  lcd.print(secs / 60);
  lcd.print(":");
  if (secs % 60 < 10) lcd.print("0");
  lcd.print(secs % 60);
  lcd.print("        ");
}

void loadMaze(int index) {
  current = index;
  px = 0;
  py = 0;
  moves = 0;
  solved = false;
  exitX = 7;
  exitY = 7;
  for (int y = 0; y < 8; y++) {
    for (int x = 0; x < 8; x++) {
      if (MAZES[current][y][x] == 'E') {
        exitX = x;
        exitY = y;
      }
    }
  }
  startedAt = millis();
  lcd.clear();
  drawBoard();
  showStatus();
}

// Returns the direction of the push: dx or dy is -1, 0 or 1 (never both).
void readStick(int &dx, int &dy) {
  int xv = analogRead(JOY_X) - 512;
  int yv = analogRead(JOY_Y) - 512;
  int ax = xv < 0 ? -xv : xv;
  int ay = yv < 0 ? -yv : yv;
  dx = 0;
  dy = 0;
  if (ax < DEADZONE && ay < DEADZONE) {
    return;
  }
  if (ax >= ay) {
    dx = (xv > 0) ? 1 : -1;
  } else {
    dy = (yv > 0) ? 1 : -1;
  }
}

void tryMove(int dx, int dy) {
  int nx = px + dx;
  int ny = py + dy;
  if (nx < 0 || nx > 7 || ny < 0 || ny > 7) {
    return;
  }
  if (wallAt(nx, ny)) {
    return;
  }
  px = nx;
  py = ny;
  moves++;
  if (px == exitX && py == exitY) {
    solved = true;
  }
}

// True once per press, after a 40 ms debounce.
bool buttonPressed() {
  static bool lastLevel = HIGH;
  static unsigned long lastChange = 0;
  bool level = digitalRead(RESET_PIN);
  if (level != lastLevel && millis() - lastChange > 40) {
    lastChange = millis();
    lastLevel = level;
    if (level == LOW) {
      return true;
    }
  }
  return false;
}

void playSolved() {
  tone(BUZZER_PIN, 1200, 150);
  delay(180);
  tone(BUZZER_PIN, 1600, 300);
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Solved in ");
  lcd.print(moves);
  lcd.setCursor(0, 1);
  lcd.print("next maze...");
  delay(2000);
  loadMaze((current + 1) % MAZE_COUNT);
}

void setup() {
  pinMode(RESET_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  matrix.begin(0x70);
  matrix.setBrightness(4);
  lcd.init();
  lcd.backlight();
  loadMaze(0);
}

void loop() {
  if (buttonPressed()) {
    loadMaze((current + 1) % MAZE_COUNT);
    return;
  }

  unsigned long now = millis();

  if (now - lastBlink >= 300) {
    lastBlink = now;
    blinkOn = !blinkOn;
    drawBoard();
  }

  if (now - lastMove >= MOVE_DELAY) {
    int dx = 0;
    int dy = 0;
    readStick(dx, dy);
    if (dx != 0 || dy != 0) {
      lastMove = now;
      tryMove(dx, dy);
      drawBoard();
      showStatus();
      if (solved) {
        playSolved();
        return;
      }
    }
  }

  unsigned long secs = (now - startedAt) / 1000;
  if (secs != lastSecs) {
    showStatus();
  }
}
