// Three-button typing pad for the Arduino MKR Zero.
// Each button types one phrase into the PC when it is pressed.
#include <Keyboard.h>

const int BUTTON_PINS[3] = {2, 3, 4};
const char* PHRASES[3] = {"Hello from the MKR Zero", "Meeting notes: ", "Thanks!"};

bool lastState[3] = {HIGH, HIGH, HIGH};
unsigned long lastChange[3] = {0, 0, 0};
const unsigned long DEBOUNCE_MS = 30;

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(BUTTON_PINS[i], INPUT_PULLUP);
  }
  Keyboard.begin();
}

void loop() {
  for (int i = 0; i < 3; i++) {
    bool state = digitalRead(BUTTON_PINS[i]);
    if (state != lastState[i] && millis() - lastChange[i] > DEBOUNCE_MS) {
      lastChange[i] = millis();
      lastState[i] = state;
      if (state == LOW) {            // pressed: the button ties the pin to GND
        Keyboard.print(PHRASES[i]);
      }
    }
  }
}
