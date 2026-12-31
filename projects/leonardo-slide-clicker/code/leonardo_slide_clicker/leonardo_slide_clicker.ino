// Slide clicker: the next button sends Page Down, the previous button sends Page Up.
// The LED flashes on every press so you can see the board registered it.
#include <Keyboard.h>

const byte NEXT_BTN = 2;
const byte PREV_BTN = 3;
const byte LED_PIN = 4;

int lastNext = HIGH;
int lastPrev = HIGH;

void flash() {
  digitalWrite(LED_PIN, HIGH);
  delay(60);
  digitalWrite(LED_PIN, LOW);
}

void setup() {
  pinMode(NEXT_BTN, INPUT_PULLUP);
  pinMode(PREV_BTN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  Keyboard.begin();
}

void loop() {
  int n = digitalRead(NEXT_BTN);
  if (lastNext == HIGH && n == LOW) {
    Keyboard.write(KEY_PAGE_DOWN);
    flash();
    delay(150);                    // debounce
  }
  lastNext = n;

  int p = digitalRead(PREV_BTN);
  if (lastPrev == HIGH && p == LOW) {
    Keyboard.write(KEY_PAGE_UP);
    flash();
    delay(150);
  }
  lastPrev = p;
}
