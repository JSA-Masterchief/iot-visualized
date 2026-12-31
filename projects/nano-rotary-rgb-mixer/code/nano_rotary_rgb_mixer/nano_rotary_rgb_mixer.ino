// RGB mixer: KY-040 on D2 (CLK), D3 (DT), D4 (SW); LEDs on PWM pins D9 red, D10 green, D11 blue;
// 16x2 LCD on A4 (SDA) / A5 (SCL) at 0x27.

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const int PIN_CLK = 2;
const int PIN_DT = 3;
const int PIN_SW = 4;
const int PIN_RED = 9;
const int PIN_GREEN = 10;
const int PIN_BLUE = 11;
const int STEP = 8;

LiquidCrystal_I2C lcd(0x27, 16, 2);

int levels[3] = {0, 0, 0};       // red, green, blue
const int PINS[3] = {PIN_RED, PIN_GREEN, PIN_BLUE};
const char NAMES[3] = {'R', 'G', 'B'};
int selected = 0;

int lastClk = HIGH;
bool lastSw = HIGH;
unsigned long lastSwMs = 0;

void applyLevels() {
  for (int i = 0; i < 3; i++) {
    analogWrite(PINS[i], levels[i]);
  }
}

void showLevels() {
  lcd.setCursor(0, 0);
  for (int i = 0; i < 3; i++) {
    lcd.print(i == selected ? '>' : ' ');
    lcd.print(NAMES[i]);
    lcd.print(' ');
    if (levels[i] < 100) lcd.print(' ');
    if (levels[i] < 10) lcd.print(' ');
    lcd.print(levels[i]);
    lcd.print(' ');
  }
  lcd.setCursor(0, 1);
  lcd.print("mix ");
  for (int i = 0; i < 3; i++) {
    lcd.print(levels[i] * 100 / 255);
    lcd.print("% ");
  }
  lcd.print("      ");
}

void readKnob() {
  int clk = digitalRead(PIN_CLK);
  if (clk != lastClk && clk == LOW) {          // one click on the falling edge of CLK
    if (digitalRead(PIN_DT) == HIGH) {
      levels[selected] = min(255, levels[selected] + STEP);
    } else {
      levels[selected] = max(0, levels[selected] - STEP);
    }
    applyLevels();
    showLevels();
  }
  lastClk = clk;
}

void readButton() {
  bool sw = digitalRead(PIN_SW);
  if (lastSw == HIGH && sw == LOW && millis() - lastSwMs > 250) {
    selected = (selected + 1) % 3;
    lastSwMs = millis();
    showLevels();
  }
  lastSw = sw;
}

void setup() {
  pinMode(PIN_CLK, INPUT_PULLUP);
  pinMode(PIN_DT, INPUT_PULLUP);
  pinMode(PIN_SW, INPUT_PULLUP);
  pinMode(PIN_RED, OUTPUT);
  pinMode(PIN_GREEN, OUTPUT);
  pinMode(PIN_BLUE, OUTPUT);
  applyLevels();

  lcd.init();
  lcd.backlight();
  showLevels();
}

void loop() {
  readKnob();
  readButton();
}
