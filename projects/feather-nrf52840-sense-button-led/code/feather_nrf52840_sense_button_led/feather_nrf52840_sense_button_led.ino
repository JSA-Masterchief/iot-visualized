#include <Adafruit_TinyUSB.h>  // brings in the USB serial (Serial) that the core links against

// Button lights an LED on the Adafruit Feather nRF52840 Sense.
// Button: D5 to GND, using the internal pull-up. Pressed reads LOW.
// LED: D6 through 220 Ohm to GND.

const uint8_t BUTTON_PIN = 5;
const uint8_t LED_PIN = 6;
const uint32_t DEBOUNCE_MS = 10;  // tune on the bench: raise it if one press flickers

int lastRaw = HIGH;
int stable = HIGH;
uint32_t changedAt = 0;

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  Serial.begin(115200);
}

void loop() {
  int raw = digitalRead(BUTTON_PIN);
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = millis();
  }

  if (raw != stable && millis() - changedAt >= DEBOUNCE_MS) {
    stable = raw;
    bool pressed = (stable == LOW);
    digitalWrite(LED_PIN, pressed ? HIGH : LOW);
    Serial.println(pressed ? "pressed" : "released");
  }
}
