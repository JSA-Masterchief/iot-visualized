// Two-team scoreboard on the Seeed XIAO SAMD21.
// Red (D0) and blue (D1) add a point. Reset (D2) clears the match.
// A team that reaches 11 wins, and presses are ignored until reset.
#include <Wire.h>
#include <DFRobot_RGBLCD1602.h>

const int RED_BUTTON = 0;
const int BLUE_BUTTON = 1;
const int RESET_BUTTON = 2;
const int WIN_SCORE = 11;

DFRobot_RGBLCD1602 lcd(16, 2);
int redScore = 0;
int blueScore = 0;
bool lastRed = HIGH;
bool lastBlue = HIGH;
bool lastReset = HIGH;

void draw() {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("RED ");
  lcd.print(redScore);
  lcd.print("  BLUE ");
  lcd.print(blueScore);

  lcd.setCursor(0, 1);
  if (redScore >= WIN_SCORE) {
    lcd.print("RED WINS");
  } else if (blueScore >= WIN_SCORE) {
    lcd.print("BLUE WINS");
  }
}

void setup() {
  pinMode(RED_BUTTON, INPUT_PULLUP);
  pinMode(BLUE_BUTTON, INPUT_PULLUP);
  pinMode(RESET_BUTTON, INPUT_PULLUP);
  Wire.begin();
  lcd.init();
  draw();
}

void loop() {
  bool over = (redScore >= WIN_SCORE || blueScore >= WIN_SCORE);

  bool red = digitalRead(RED_BUTTON);
  bool blue = digitalRead(BLUE_BUTTON);
  bool reset = digitalRead(RESET_BUTTON);

  if (reset == LOW && lastReset == HIGH) {
    redScore = 0;
    blueScore = 0;
    draw();
  } else if (!over && red == LOW && lastRed == HIGH) {
    redScore++;
    draw();
  } else if (!over && blue == LOW && lastBlue == HIGH) {
    blueScore++;
    draw();
  }

  lastRed = red;
  lastBlue = blue;
  lastReset = reset;
  delay(30);
}
