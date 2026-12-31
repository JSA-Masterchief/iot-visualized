// USB macro pad with an arm switch. A 4x4 keypad sends keyboard shortcuts, the rotary encoder
// sends arrow keys and Enter. The mode button arms or disarms the pad (A1 armed, A2 disarmed).
#include <Keypad.h>
#include <Keyboard.h>

const byte ROWS = 4;
const byte COLS = 4;
char keymap[ROWS][COLS] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};
byte rowPins[ROWS] = {4, 5, 6, 7};
byte colPins[COLS] = {8, 9, 10, 11};
Keypad pad = Keypad(makeKeymap(keymap), rowPins, colPins, ROWS, COLS);

const byte ENC_A = 2;
const byte ENC_B = 3;
const byte ENC_SW = 12;
const byte MODE_BTN = A0;
const byte ARMED_LED = A1;
const byte PAUSED_LED = A2;

bool armed = false;
int lastMode = HIGH;
int lastEncA = HIGH;
int lastSw = HIGH;

void ctrlKey(char letter) {
  Keyboard.press(KEY_LEFT_CTRL);
  Keyboard.press(letter);
  delay(10);
  Keyboard.releaseAll();
}

void sendKey(char k) {
  switch (k) {
    case '1': ctrlKey('c'); break;
    case '2': ctrlKey('v'); break;
    case '3': ctrlKey('z'); break;
    case '4': ctrlKey('y'); break;
    case '5': ctrlKey('a'); break;
    case '6': ctrlKey('s'); break;
    case 'A': Keyboard.write(KEY_ESC); break;
    case 'B': Keyboard.write(KEY_TAB); break;
    default: break;                       // other keys do nothing
  }
}

void setup() {
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  pinMode(ENC_SW, INPUT_PULLUP);
  pinMode(MODE_BTN, INPUT_PULLUP);
  pinMode(ARMED_LED, OUTPUT);
  pinMode(PAUSED_LED, OUTPUT);
  Keyboard.begin();
  digitalWrite(PAUSED_LED, HIGH);
}

void loop() {
  int m = digitalRead(MODE_BTN);
  if (lastMode == HIGH && m == LOW) {
    armed = !armed;
    digitalWrite(ARMED_LED, armed ? HIGH : LOW);
    digitalWrite(PAUSED_LED, armed ? LOW : HIGH);
    delay(200);                           // debounce
  }
  lastMode = m;

  if (armed) {
    char k = pad.getKey();
    if (k) sendKey(k);

    // Encoder: a falling edge on A, B tells the direction.
    int a = digitalRead(ENC_A);
    if (lastEncA == HIGH && a == LOW) {
      if (digitalRead(ENC_B) == HIGH) Keyboard.write(KEY_DOWN_ARROW);
      else Keyboard.write(KEY_UP_ARROW);
    }
    lastEncA = a;

    int s = digitalRead(ENC_SW);
    if (lastSw == HIGH && s == LOW) Keyboard.write(KEY_RETURN);
    lastSw = s;
  } else {
    lastEncA = digitalRead(ENC_A);
    lastSw = digitalRead(ENC_SW);
  }
  delay(2);
}
