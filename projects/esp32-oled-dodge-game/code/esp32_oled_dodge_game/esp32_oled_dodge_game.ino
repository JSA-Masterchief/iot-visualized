// Dodge game on a 128x64 OLED, ESP32 DevKitC.
// Wiring: OLED (I2C, 0x3C) VCC -> 3V3, GND -> GND, SDA -> GPIO21, SCL -> GPIO22
//         left button one leg -> GPIO32, right button one leg -> GPIO33,
//         other legs -> GND (INPUT_PULLUP, press reads LOW)
//         passive buzzer + -> GPIO25, - -> GND

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int LEFT_PIN = 32;
const int RIGHT_PIN = 33;
const int CHIME_PIN = 25;

const int COLS = 8;                 // 8 columns of 16 pixels
const int ROWS = 8;                 // 8 rows of 8 pixels; the ship is on the bottom row
const int BLOCK_CHANCE = 45;        // percent chance that a new top row has a block
const unsigned long DEBOUNCE_MS = 30;
const unsigned long CHIRP_MS = 25;

Adafruit_SSD1306 display(128, 64, &Wire, -1);

bool grid[ROWS][COLS];
int player = COLS / 2;
int score = 0;
bool started = false;
bool gameOver = false;
unsigned long lastTick = 0;

bool lastRaw[2] = {false, false};
bool stableRaw[2] = {false, false};
unsigned long changedAt[2] = {0, 0};
const int BUTTON_PIN[2] = {LEFT_PIN, RIGHT_PIN};

// True on the press edge of button i (0 = left, 1 = right), after a debounce.
bool pressedEdge(int i, unsigned long now) {
  bool raw = (digitalRead(BUTTON_PIN[i]) == LOW);
  if (raw != lastRaw[i]) {
    lastRaw[i] = raw;
    changedAt[i] = now;
  }
  if (now - changedAt[i] >= DEBOUNCE_MS && raw != stableRaw[i]) {
    stableRaw[i] = raw;
    return raw;
  }
  return false;
}

// The falling speed: 500 ms per row at the start, down to 150 ms.
unsigned long tickMs() {
  long ms = 500 - score * 12;
  if (ms < 150) {
    ms = 150;
  }
  return (unsigned long)ms;
}

void clearGrid() {
  for (int r = 0; r < ROWS; r++) {
    for (int c = 0; c < COLS; c++) {
      grid[r][c] = false;
    }
  }
}

void startGame(unsigned long now) {
  clearGrid();
  player = COLS / 2;
  score = 0;
  started = true;
  gameOver = false;
  lastTick = now;
  Serial.println("new game");
}

// Move every row down one, and put a new row (maybe with a block) at the top.
void stepRows() {
  for (int r = ROWS - 1; r > 0; r--) {
    for (int c = 0; c < COLS; c++) {
      grid[r][c] = grid[r - 1][c];
    }
  }
  for (int c = 0; c < COLS; c++) {
    grid[0][c] = false;
  }
  if (random(100) < BLOCK_CHANCE) {
    grid[0][random(COLS)] = true;
  }
}

void drawFrame() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);

  if (!started) {
    display.setTextSize(2);
    display.setCursor(4, 8);
    display.print("DODGE");
    display.setTextSize(1);
    display.setCursor(4, 40);
    display.print("press a button to start");
  } else if (gameOver) {
    display.setTextSize(2);
    display.setCursor(4, 4);
    display.print("CRASH");
    display.setTextSize(1);
    display.setCursor(4, 34);
    display.print("score ");
    display.print(score);
    display.setCursor(4, 50);
    display.print("press a button again");
  } else {
    for (int r = 0; r < ROWS; r++) {
      for (int c = 0; c < COLS; c++) {
        if (grid[r][c]) {
          display.fillRect(c * 16 + 3, r * 8 + 1, 10, 6, SSD1306_WHITE);
        }
      }
    }
    // The ship: a small triangle on the bottom row.
    int x = player * 16 + 8;
    display.fillTriangle(x, 56, x - 6, 63, x + 6, 63, SSD1306_WHITE);
  }
  display.display();
}

void setup() {
  pinMode(LEFT_PIN, INPUT_PULLUP);
  pinMode(RIGHT_PIN, INPUT_PULLUP);
  pinMode(CHIME_PIN, OUTPUT);
  randomSeed(micros());
  Serial.begin(115200);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  clearGrid();
  drawFrame();
}

void loop() {
  unsigned long now = millis();
  bool left = pressedEdge(0, now);
  bool right = pressedEdge(1, now);

  if (!started || gameOver) {
    if (left || right) {
      startGame(now);
    }
  } else {
    if (left && player > 0) {
      player--;
      tone(CHIME_PIN, 1000, CHIRP_MS);
    }
    if (right && player < COLS - 1) {
      player++;
      tone(CHIME_PIN, 1000, CHIRP_MS);
    }

    if (now - lastTick >= tickMs()) {
      lastTick = now;
      stepRows();
      score++;
      if (grid[ROWS - 1][player]) {
        gameOver = true;
        tone(CHIME_PIN, 220, 500);
        Serial.print("crash, score ");
        Serial.println(score);
      }
    }
  }

  static unsigned long lastDraw = 0;
  if (now - lastDraw >= 40) {        // about 25 frames a second
    lastDraw = now;
    drawFrame();
  }
}
