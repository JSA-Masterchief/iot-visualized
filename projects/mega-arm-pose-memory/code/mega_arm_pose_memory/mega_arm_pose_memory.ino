// Three-servo arm with pose memory. Joints: Base (D2), Elbow (D3), Grip (D4).
// A, B, C pick a joint. 2 moves it up 5 degrees, 8 moves it down 5 degrees.
// * cycles the memory slot (1 to 3), # saves the current pose there, D plays it back.
#include <Keypad.h>
#include <LiquidCrystal.h>
#include <Servo.h>
#include <string.h>

const byte ROWS = 4;
const byte COLS = 4;
char keymap[ROWS][COLS] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};
byte rowPins[ROWS] = {22, 23, 24, 25};
byte colPins[COLS] = {26, 27, 28, 29};
Keypad pad = Keypad(makeKeymap(keymap), rowPins, colPins, ROWS, COLS);

LiquidCrystal lcd(40, 41, 42, 43, 44, 45);
Servo joint[3];
const byte JOINT_PIN[3] = {2, 3, 4};
const char *JOINT_NAME[3] = {"Base", "Elbow", "Grip"};
const int STEP_DELAY_MS = 12;

int angle[3] = {90, 90, 90};
int pose[3][3];
bool saved[3] = {false, false, false};
byte selJoint = 0;
byte slot = 0;

void writeAll() {
  for (byte j = 0; j < 3; j++) joint[j].write(angle[j]);
}

void moveTo(const int target[3]) {
  // All joints step together, one degree at a time, so the arm moves in a smooth line.
  bool moving = true;
  while (moving) {
    moving = false;
    for (byte j = 0; j < 3; j++) {
      if (angle[j] < target[j]) { angle[j]++; moving = true; }
      else if (angle[j] > target[j]) { angle[j]--; moving = true; }
    }
    writeAll();
    delay(STEP_DELAY_MS);
  }
}

void showScreen() {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Joint: ");
  lcd.print(JOINT_NAME[selJoint]);
  lcd.setCursor(0, 1);
  lcd.print("Angles ");
  lcd.print(angle[0]); lcd.print(" ");
  lcd.print(angle[1]); lcd.print(" ");
  lcd.print(angle[2]);
  lcd.setCursor(0, 2);
  lcd.print("Slot ");
  lcd.print(slot + 1);
  lcd.print(saved[slot] ? " saved" : " empty");
  lcd.setCursor(0, 3);
  lcd.print("A/B/C pick 2/8 move");
}

void setup() {
  for (byte j = 0; j < 3; j++) joint[j].attach(JOINT_PIN[j]);
  writeAll();
  lcd.begin(20, 4);
  showScreen();
}

void loop() {
  char k = pad.getKey();
  if (!k) return;

  if (k == 'A') selJoint = 0;
  else if (k == 'B') selJoint = 1;
  else if (k == 'C') selJoint = 2;
  else if (k == '2' || k == '8') {
    int d = (k == '2') ? 5 : -5;
    angle[selJoint] = constrain(angle[selJoint] + d, 0, 180);
    writeAll();
  } else if (k == '*') {
    slot = (slot + 1) % 3;
  } else if (k == '#') {
    for (byte j = 0; j < 3; j++) pose[slot][j] = angle[j];
    saved[slot] = true;
  } else if (k == 'D') {
    if (saved[slot]) moveTo(pose[slot]);
  }
  showScreen();
}
