// Button steps through three frames on the UNO R4 WiFi's 12 x 8 LED matrix.
// Button: D2 to GND, using the internal pull-up. Pressed reads LOW.
// The frames are defined in the Arduino_LED_Matrix library (gallery.h).

#include "Arduino_LED_Matrix.h"

ArduinoLEDMatrix matrix;

const uint8_t BUTTON_PIN = 2;
const uint32_t DEBOUNCE_MS = 10;  // tune on the bench: raise it if one press counts twice

const uint32_t* faces[] = {
  LEDMATRIX_EMOJI_HAPPY,
  LEDMATRIX_EMOJI_SAD,
  LEDMATRIX_HEART_BIG,
};
const int FACE_COUNT = sizeof(faces) / sizeof(faces[0]);

int lastRaw = HIGH;
int stable = HIGH;
uint32_t changedAt = 0;
int faceIndex = 0;
unsigned long pressCount = 0;

void setup() {
  Serial.begin(115200);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  matrix.begin();
  matrix.loadFrame(faces[faceIndex]);
}

void loop() {
  int raw = digitalRead(BUTTON_PIN);
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = millis();
  }

  if (raw != stable && millis() - changedAt >= DEBOUNCE_MS) {
    stable = raw;
    if (stable == LOW) {          // a press, not a release
      pressCount++;
      faceIndex = (faceIndex + 1) % FACE_COUNT;
      matrix.loadFrame(faces[faceIndex]);
      Serial.print("press ");
      Serial.println(pressCount);
    }
  }
}
