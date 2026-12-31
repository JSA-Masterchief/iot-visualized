// Scroll pad for the Adafruit ItsyBitsy M4 (USB mouse).
// D2 scrolls up, D3 scrolls down, and D4 clicks the left button.
// Holding a scroll button repeats the step every 80 ms.
#include <Mouse.h>

const int UP_PIN = 2;
const int DOWN_PIN = 3;
const int CLICK_PIN = 4;
const unsigned long REPEAT_MS = 80;

unsigned long lastStep = 0;
bool lastClick = HIGH;

void setup() {
  pinMode(UP_PIN, INPUT_PULLUP);
  pinMode(DOWN_PIN, INPUT_PULLUP);
  pinMode(CLICK_PIN, INPUT_PULLUP);
  Mouse.begin();
}

void loop() {
  bool up = (digitalRead(UP_PIN) == LOW);
  bool down = (digitalRead(DOWN_PIN) == LOW);

  if ((up || down) && millis() - lastStep >= REPEAT_MS) {
    lastStep = millis();
    Mouse.move(0, 0, up ? 1 : -1);      // positive wheel = scroll up
  }

  bool click = (digitalRead(CLICK_PIN) == LOW);
  if (click && !lastClick) {
    Mouse.click(MOUSE_LEFT);
  }
  lastClick = click;

  delay(5);
}
