// Stepper camera slider: encoder menu sets shots and interval; a 28BYJ-48 steps the carriage between marks.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot
//         encoder A -> D6, B -> D7, C -> GND_1, SW1 -> D8, SW2 -> GND_2
//         ULN2003A IN1-IN4 -> A0-A3, E -> GND_1, COM -> 5V; motor RED -> 5V, BLUE/PINK/YELLOW/ORANGE -> OUT1-OUT4
// Libraries: "LiquidCrystal"  (the stepper is driven by hand with a half-step table)

#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7
const int ENC_A = 6;
const int ENC_B = 7;
const int ENC_BUTTON = 8;
const int MOTOR_PINS[4] = {A0, A1, A2, A3};
const int HALF[8][4] = {{1,0,0,0},{1,1,0,0},{0,1,0,0},{0,1,1,0},{0,0,1,0},{0,0,1,1},{0,0,0,1},{1,0,0,1}};
const long RUN_STEPS = 2048;             // total carriage travel in motor steps; measure your rail
int phase = 0;

enum Mode { MENU, RUNNING };
Mode mode = MENU;
int field = 0;                           // 0 shots, 1 interval, 2 start
int shots = 10;                          // 2 to 200
int intervalS = 3;                       // 1 to 30 seconds
int lastA = HIGH;
long position = 0;                       // motor steps from the start mark
int shotsDone = 0;
long movePerShot = 0;
long moveLeft = 0;
unsigned long waitUntil = 0;
bool waiting = false;

void setMotor(int p) {
  for (int i = 0; i < 4; i++) digitalWrite(MOTOR_PINS[i], HALF[p][i]);
}

void stepOne(int dir) {                  // one half-step; dir +1 forward, -1 back
  phase = (phase + dir + 8) % 8;
  setMotor(phase);
  position += dir;
  delay(2);
}

int readEncoder() {                      // +1 clockwise, -1 counter-clockwise, 0 none
  int a = digitalRead(ENC_A);
  int d = 0;
  if (lastA == HIGH && a == LOW) {       // falling edge of A
    d = digitalRead(ENC_B) == HIGH ? +1 : -1;
  }
  lastA = a;
  return d;
}

bool buttonPressed() {
  if (digitalRead(ENC_BUTTON) == LOW) {
    delay(30);
    if (digitalRead(ENC_BUTTON) == LOW) {
      while (digitalRead(ENC_BUTTON) == LOW) {}
      return true;
    }
  }
  return false;
}

void drawMenu() {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print(field == 0 ? "> " : "  ");
  lcd.print("shots ");
  lcd.print(shots);
  lcd.setCursor(0, 1);
  lcd.print(field == 1 ? "> " : "  ");
  lcd.print("every ");
  lcd.print(intervalS);
  lcd.print("s");
  lcd.print(field == 2 ? "  > START" : "");
}

void startRun() {
  mode = RUNNING;
  shotsDone = 0;
  movePerShot = RUN_STEPS / shots;
  moveLeft = movePerShot;
  waiting = false;
}

void stopRun() {
  mode = MENU;
  lcd.clear();
  lcd.print("stopped, rewind");
  // rewind to the start mark at the same slow speed
  while (position > 0) stepOne(-1);
  mode = MENU;
}

void setup() {
  Serial.begin(9600);
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  pinMode(ENC_BUTTON, INPUT_PULLUP);
  for (int i = 0; i < 4; i++) pinMode(MOTOR_PINS[i], OUTPUT);
  lcd.begin(16, 2);
  lastA = digitalRead(ENC_A);
  drawMenu();
}

void loop() {
  if (mode == MENU) {
    int d = readEncoder();
    if (d != 0) {
      if (field == 0) shots = constrain(shots + d, 2, 200);
      if (field == 1) intervalS = constrain(intervalS + d, 1, 30);
      drawMenu();
    }
    if (buttonPressed()) {
      if (field == 2) {
        startRun();
      } else {
        field++;
      }
      drawMenu();
    }
    delay(2);
    return;
  }

  // RUNNING: check for a press to cancel, then move or wait one step at a time
  if (buttonPressed()) {
    stopRun();
    drawMenu();
    return;
  }

  if (waiting) {
    if (millis() >= waitUntil) waiting = false;
    lcd.setCursor(0, 1);
    lcd.print("wait ");
    lcd.print(shotsDone);
    lcd.print("/");
    lcd.print(shots);
    lcd.print("    ");
    delay(20);
    return;
  }

  if (moveLeft > 0) {
    stepOne(+1);
    moveLeft--;
    if (moveLeft == 0) {
      shotsDone++;
      Serial.print("shot ");
      Serial.println(shotsDone);
      if (shotsDone >= shots) {
        stopRun();
        drawMenu();
        return;
      }
      waiting = true;
      waitUntil = millis() + intervalS * 1000UL;
      moveLeft = movePerShot;
    }
  }
  lcd.setCursor(0, 0);
  lcd.print("running ");
  lcd.print(shotsDone);
  lcd.print("/");
  lcd.print(shots);
  lcd.print("   ");
}
