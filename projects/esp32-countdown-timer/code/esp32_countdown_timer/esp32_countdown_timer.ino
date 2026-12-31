// Countdown timer on a SparkFun Thing Plus ESP32.
// 7-segment backpack and rotary knob (seesaw, address 0x36) on the I2C bus.
// Start button on GPIO27, reset button on GPIO21, buzzer on GPIO33, run LED on GPIO14.
// The knob's own push switch (seesaw pin 24) also starts and pauses.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>
#include <Adafruit_seesaw.h>

const int START_PIN = 27;
const int RESET_PIN = 21;
const int BUZZ_PIN = 33;
const int LED_PIN = 14;
const uint8_t KNOB_ADDR = 0x36;
const int SS_SWITCH = 24;

Adafruit_7segment seg;
Adafruit_seesaw knob;

enum Mode { SETTING, RUNNING, PAUSED, DONE };
Mode mode = SETTING;
long setMinutes = 5;
long remainingMs = 0;
unsigned long lastTick = 0;
int32_t knobPos = 0;
bool lastStart = HIGH, lastReset = HIGH, lastKnob = HIGH;
unsigned long lastDisplay = 0;

void showTime(long ms) {
  long secs = (ms + 999) / 1000;
  int mm = secs / 60;
  int ss = secs % 60;
  seg.print(mm * 100 + ss);          // e.g. 5 min 30 s shows 530
  seg.drawColon(mode == RUNNING && (millis() / 500) % 2 == 0);
  seg.writeDisplay();
}

void beep(int times) {
  for (int i = 0; i < times; i++) {
    ledcWriteTone(BUZZ_PIN, 2600);
    delay(180);
    ledcWriteTone(BUZZ_PIN, 0);
    delay(150);
  }
}

void toggleRun() {
  if (mode == SETTING || mode == PAUSED) {
    if (mode == SETTING) remainingMs = setMinutes * 60000L;
    mode = RUNNING;
    lastTick = millis();
    digitalWrite(LED_PIN, HIGH);
  } else if (mode == RUNNING) {
    mode = PAUSED;
    digitalWrite(LED_PIN, LOW);
  } else if (mode == DONE) {
    mode = SETTING;
    remainingMs = setMinutes * 60000L;
  }
}

void resetTimer() {
  mode = SETTING;
  remainingMs = setMinutes * 60000L;
  digitalWrite(LED_PIN, LOW);
  ledcWriteTone(BUZZ_PIN, 0);
}

void setup() {
  Serial.begin(115200);
  pinMode(START_PIN, INPUT_PULLUP);
  pinMode(RESET_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(BUZZ_PIN, 2600, 8);
  ledcWriteTone(BUZZ_PIN, 0);

  Wire.begin();
  seg.begin(0x70);
  seg.setBrightness(8);
  if (!knob.begin(KNOB_ADDR)) Serial.println("Rotary knob not found at 0x36");
  knob.pinMode(SS_SWITCH, INPUT_PULLUP);
  knob.setEncoderPosition(setMinutes);
  remainingMs = setMinutes * 60000L;
  showTime(remainingMs);
}

void loop() {
  // Setting: the knob sets minutes (0 to 99).
  if (mode == SETTING) {
    int32_t pos = knob.getEncoderPosition();
    if (pos != knobPos) {
      knobPos = pos;
      setMinutes = constrain(pos, 0, 99);
      if (setMinutes != pos) knob.setEncoderPosition(setMinutes);
      remainingMs = setMinutes * 60000L;
    }
  }

  // Start and pause buttons (the knob press works too).
  bool s = digitalRead(START_PIN);
  bool k = knob.digitalRead(SS_SWITCH);
  if ((lastStart == HIGH && s == LOW) || (lastKnob == HIGH && k == LOW)) {
    delay(30);
    if (mode != DONE && remainingMs == 0 && mode == SETTING) remainingMs = setMinutes * 60000L;
    toggleRun();
  }
  lastStart = s;
  lastKnob = k;

  bool r = digitalRead(RESET_PIN);
  if (lastReset == HIGH && r == LOW) {
    delay(30);
    resetTimer();
  }
  lastReset = r;

  // Count down while running.
  if (mode == RUNNING) {
    unsigned long now = millis();
    remainingMs -= (long)(now - lastTick);
    lastTick = now;
    if (remainingMs <= 0) {
      remainingMs = 0;
      mode = DONE;
      digitalWrite(LED_PIN, LOW);
      beep(3);
    }
  }

  if (millis() - lastDisplay > 100) {
    lastDisplay = millis();
    showTime(remainingMs);
  }
  delay(10);
}
