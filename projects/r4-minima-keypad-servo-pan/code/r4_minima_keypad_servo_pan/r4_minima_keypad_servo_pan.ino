// Keypad sets a servo angle on the UNO R4 Minima. Type up to three digits, # moves the servo,
// * clears the typing. A, B, C jump to 0, 90 and 180 degrees. The LED blinks while it moves.
#include <Keypad.h>
#include <Servo.h>

const byte ROWS = 4;
const byte COLS = 4;
char keymap[ROWS][COLS] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};
byte rowPins[ROWS] = {2, 3, 4, 5};
byte colPins[COLS] = {6, 7, 8, 9};
Keypad pad = Keypad(makeKeymap(keymap), rowPins, colPins, ROWS, COLS);

const byte SERVO_PIN = 10;
const byte LED_PIN = 11;
Servo pan;
int angle = 90;
int typed = -1;

void moveTo(int target) {
  digitalWrite(LED_PIN, HIGH);
  while (angle != target) {
    angle += (target > angle) ? 1 : -1;
    pan.write(angle);
    delay(10);
  }
  digitalWrite(LED_PIN, LOW);
}

void setup() {
  Serial.begin(9600);
  pinMode(LED_PIN, OUTPUT);
  pan.attach(SERVO_PIN);
  pan.write(angle);
  Serial.println("Type an angle, then #");
}

void loop() {
  char k = pad.getKey();
  if (!k) return;

  if (k >= '0' && k <= '9') {
    int next = (typed < 0 ? 0 : typed) * 10 + (k - '0');
    if (next <= 180) typed = next;
    Serial.print("typing ");
    Serial.println(typed);
  } else if (k == '#') {
    if (typed >= 0) {
      Serial.print("moving to ");
      Serial.println(typed);
      moveTo(typed);
      typed = -1;
    }
  } else if (k == '*') {
    typed = -1;
  } else if (k == 'A') {
    moveTo(0);
  } else if (k == 'B') {
    moveTo(90);
  } else if (k == 'C') {
    moveTo(180);
  }
}
