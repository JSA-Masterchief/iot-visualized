// Rotary knob scroll: each click of the encoder scrolls the mouse wheel,
// and pressing the knob sends a middle click. The LED blinks on each action.
#include <Mouse.h>

const byte ENC_A = 2;
const byte ENC_B = 3;
const byte ENC_SW = 4;
const byte LED_PIN = 5;
const int SCROLL_STEP = 1;      // wheel notches per click

int lastA = HIGH;
int lastSw = HIGH;

void blink() {
  digitalWrite(LED_PIN, HIGH);
  delay(15);
  digitalWrite(LED_PIN, LOW);
}

void setup() {
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  pinMode(ENC_SW, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  Mouse.begin();
}

void loop() {
  int a = digitalRead(ENC_A);
  if (lastA == HIGH && a == LOW) {          // one falling edge of A is one click
    if (digitalRead(ENC_B) == HIGH) Mouse.move(0, 0, -SCROLL_STEP);
    else Mouse.move(0, 0, SCROLL_STEP);
    blink();
  }
  lastA = a;

  int s = digitalRead(ENC_SW);
  if (lastSw == HIGH && s == LOW) {
    Mouse.click(MOUSE_MIDDLE);
    blink();
    delay(150);                              // debounce
  }
  lastSw = s;
  delay(2);
}
