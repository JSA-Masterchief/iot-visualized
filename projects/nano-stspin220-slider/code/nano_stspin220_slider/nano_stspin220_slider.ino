// Motorised slide: STSPIN220 (STEP D2, DIR D3, EN D4), limit switches D10 (left) and D11 (right),
// dial wiper on A0, 16x2 LCD on the I2C pins A4 (SDA) and A5 (SCL) at 0x27.
// DIR LOW moves left, DIR HIGH moves right. Switches are active LOW (internal pull-ups).

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const int PIN_STEP = 2;
const int PIN_DIR = 3;
const int PIN_EN = 4;
const int PIN_LIM_LEFT = 10;
const int PIN_LIM_RIGHT = 11;
const int PIN_DIAL = A0;

const unsigned long HALF_PERIOD_US = 700;   // speed of the carriage
const long MARGIN_STEPS = 40;               // keep this far away from each switch

LiquidCrystal_I2C lcd(0x27, 16, 2);

long position = 0;     // microsteps from the left switch
long travel = 0;       // microsteps between the two switches
long target = 0;

bool leftPressed() { return digitalRead(PIN_LIM_LEFT) == LOW; }
bool rightPressed() { return digitalRead(PIN_LIM_RIGHT) == LOW; }

// One microstep in the given direction.
void stepOnce(bool right) {
  digitalWrite(PIN_DIR, right ? HIGH : LOW);
  digitalWrite(PIN_STEP, HIGH);
  delayMicroseconds(HALF_PERIOD_US);
  digitalWrite(PIN_STEP, LOW);
  delayMicroseconds(HALF_PERIOD_US);
  position += right ? 1 : -1;
}

void showTwoLines(const char *top, const char *bottom) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print(top);
  lcd.setCursor(0, 1);
  lcd.print(bottom);
}

void homeSlide() {
  showTwoLines("HOMING", "to left switch");
  while (!leftPressed()) {
    stepOnce(false);
  }
  position = 0;
  delay(200);
}

void measureSlide() {
  showTwoLines("MEASURING", "to right switch");
  while (!rightPressed()) {
    stepOnce(true);
  }
  travel = position;
  delay(200);
  while (position > MARGIN_STEPS) {      // back to the start margin
    stepOnce(false);
  }
}

void setup() {
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_EN, OUTPUT);
  pinMode(PIN_LIM_LEFT, INPUT_PULLUP);
  pinMode(PIN_LIM_RIGHT, INPUT_PULLUP);
  digitalWrite(PIN_STEP, LOW);
  digitalWrite(PIN_EN, HIGH);          // EN is active high on the STSPIN220

  lcd.init();
  lcd.backlight();
  homeSlide();
  measureSlide();
}

void showPosition() {
  long percent = travel > 0 ? (position * 100) / travel : 0;
  lcd.setCursor(0, 0);
  lcd.print("POSITION ");
  lcd.print(percent);
  lcd.print("%    ");
  lcd.setCursor(0, 1);
  lcd.print("steps ");
  lcd.print(position);
  lcd.print("/");
  lcd.print(travel);
  lcd.print("     ");
}

void loop() {
  // the carriage never goes past a switch, whatever the dial says
  if (leftPressed() && position < 0) position = 0;
  if (rightPressed() && position > travel) position = travel;

  long low = MARGIN_STEPS;
  long high = travel - MARGIN_STEPS;
  long wanted = map(analogRead(PIN_DIAL), 0, 1023, low, high);
  target = constrain(wanted, low, high);

  if (position < target) {
    stepOnce(true);
  } else if (position > target) {
    stepOnce(false);
  }

  static unsigned long lastDraw = 0;
  if (millis() - lastDraw > 200) {
    lastDraw = millis();
    showPosition();
  }
}
