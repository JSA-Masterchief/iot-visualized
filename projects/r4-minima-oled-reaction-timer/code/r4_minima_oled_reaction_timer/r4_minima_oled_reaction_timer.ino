// Reaction timer: after a random wait the LED lights. Press the button and the OLED shows
// the reaction time in milliseconds and the best so far. Pressing early is a false start.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const byte BTN = 2;
const byte LED_PIN = 3;
const byte OLED_ADDR = 0x3C;
const unsigned long MIN_WAIT_MS = 2000;
const unsigned long MAX_WAIT_MS = 5000;

Adafruit_SSD1306 display(128, 32, &Wire, -1);
enum State { WAITING, GO, RESULT, EARLY };
State state = WAITING;
unsigned long stateAt = 0;
unsigned long goAt = 0;
unsigned long waitFor = 0;
unsigned long lastMs = 0;
unsigned long bestMs = 0;
int lastBtn = HIGH;

void show(const char *top, const char *bottom) {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(top);
  display.setCursor(0, 18);
  display.print(bottom);
  display.display();
}

void startRound() {
  digitalWrite(LED_PIN, LOW);
  waitFor = MIN_WAIT_MS + random(MAX_WAIT_MS - MIN_WAIT_MS);
  stateAt = millis();
  state = WAITING;
  show("Get ready...", "");
}

void setup() {
  pinMode(BTN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  randomSeed(analogRead(A0));
  display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR);
  startRound();
}

void loop() {
  int b = digitalRead(BTN);
  bool pressed = (lastBtn == HIGH && b == LOW);
  lastBtn = b;

  if (state == WAITING) {
    if (pressed) {
      state = EARLY;
      stateAt = millis();
      show("Too soon!", "Wait for the light");
    } else if (millis() - stateAt >= waitFor) {
      digitalWrite(LED_PIN, HIGH);
      goAt = millis();
      state = GO;
    }
  } else if (state == GO && pressed) {
    lastMs = millis() - goAt;
    if (bestMs == 0 || lastMs < bestMs) bestMs = lastMs;
    char top[22], bottom[22];
    sprintf(top, "Time %lu ms", lastMs);
    sprintf(bottom, "Best %lu ms", bestMs);
    show(top, bottom);
    state = RESULT;
    stateAt = millis();
  } else if ((state == RESULT || state == EARLY) && millis() - stateAt > 2500) {
    startRound();
  }
  delay(5);
}
