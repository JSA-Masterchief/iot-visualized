// USB macro pad on an ESP32-S2: four buttons send keyboard shortcuts over the native USB port.
// Wiring: button legs 1a go to GPIO1, GPIO2, GPIO3, GPIO4; legs 2b go to GND.
// Status LED: GPIO5 through 220 Ohm to the LED anode, cathode to GND.
#include "USB.h"
#include "USBHIDKeyboard.h"

USBHIDKeyboard Keyboard;

const int NUM_KEYS = 4;
const int KEY_PINS[NUM_KEYS] = {1, 2, 3, 4};
const int LED_PIN = 5;
const unsigned long DEBOUNCE_MS = 30;

bool lastState[NUM_KEYS];
unsigned long lastChange[NUM_KEYS];

void tapCtrl(char letter) {
  Keyboard.press(KEY_LEFT_CTRL);
  Keyboard.press(letter);
  delay(40);
  Keyboard.releaseAll();
}

void runKey(int index) {
  digitalWrite(LED_PIN, HIGH);
  switch (index) {
    case 0: tapCtrl('c'); break;                 // copy
    case 1: tapCtrl('v'); break;                 // paste
    case 2: tapCtrl('z'); break;                 // undo
    case 3: Keyboard.print("Thanks for reading!"); break;
  }
  delay(60);
  digitalWrite(LED_PIN, LOW);
}

void setup() {
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  for (int i = 0; i < NUM_KEYS; i++) {
    pinMode(KEY_PINS[i], INPUT_PULLUP);      // pressed = LOW
    lastState[i] = HIGH;
    lastChange[i] = 0;
  }
  Keyboard.begin();
  USB.begin();
}

void loop() {
  for (int i = 0; i < NUM_KEYS; i++) {
    bool now = digitalRead(KEY_PINS[i]);
    if (now != lastState[i] && millis() - lastChange[i] > DEBOUNCE_MS) {
      lastChange[i] = millis();
      lastState[i] = now;
      if (now == LOW) runKey(i);             // act on the press, not the release
    }
  }
}
