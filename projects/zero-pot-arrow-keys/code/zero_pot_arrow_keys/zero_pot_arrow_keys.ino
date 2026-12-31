// Pot arrow keys on the Arduino Zero (native USB port).
// The pot on A1 steers the arrow keys: left of centre repeats Up,
// right of centre repeats Down. The button on D2 presses Enter.
#include <Keyboard.h>

const int POT_PIN = A1;
const int ENTER_PIN = 2;
const int DEAD_ZONE = 120;          // ADC counts around the centre that do nothing

unsigned long lastKey = 0;
bool lastEnter = HIGH;

void setup() {
  pinMode(ENTER_PIN, INPUT_PULLUP);
  Keyboard.begin();
}

void loop() {
  int raw = analogRead(POT_PIN);     // 10-bit by default on the Zero
  int offset = raw - 512;

  if (abs(offset) > DEAD_ZONE) {
    // the further from centre, the shorter the wait between key presses
    int wait = map(abs(offset), DEAD_ZONE, 512, 400, 40);
    if (millis() - lastKey >= (unsigned long)wait) {
      lastKey = millis();
      Keyboard.write(offset < 0 ? KEY_UP_ARROW : KEY_DOWN_ARROW);
    }
  }

  bool enter = digitalRead(ENTER_PIN);
  if (enter == LOW && lastEnter == HIGH) {
    Keyboard.write(KEY_RETURN);
    delay(30);
  }
  lastEnter = enter;

  delay(10);
}
