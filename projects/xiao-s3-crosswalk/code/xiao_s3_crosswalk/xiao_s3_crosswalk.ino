// Pedestrian crossing on a XIAO ESP32-S3, pads as wired:
// request button D0 (to GND), DON'T WALK LED D1, WALK LED D3, buzzer D4, pot wiper D10,
// 24-segment bargraph on I2C (SDA D8, SCL D9).
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

const int ASK_PIN = D0;
const int STOP_LED = D1;
const int GO_LED = D3;
const int BUZZ_PIN = D4;
const int POT_PIN = D10;
const int SDA_PIN = D8;
const int SCL_PIN = D9;
const int WAIT_MS = 3000;          // time between a press and the WALK light
const int COOLDOWN_MS = 10000;     // the button is ignored after a walk

enum Phase { WAITING, PRE_WALK, WALKING, COOLDOWN };
Phase phase = WAITING;

Adafruit_24bargraph bars;
unsigned long phaseStart = 0;
unsigned long walkMs = 10000;
unsigned long lastBeep = 0;
bool lastAsk = HIGH;

void setBars(int lit) {           // lit = how many bars to show, 0 to 24
  for (int i = 0; i < 24; i++) bars.setBar(i, i < lit ? LED_GREEN : LED_OFF);
  bars.writeDisplay();
}

void setLights(bool walk) {
  digitalWrite(STOP_LED, walk ? LOW : HIGH);
  digitalWrite(GO_LED, walk ? HIGH : LOW);
}

void setup() {
  pinMode(ASK_PIN, INPUT_PULLUP);
  pinMode(STOP_LED, OUTPUT);
  pinMode(GO_LED, OUTPUT);
  Wire.begin(SDA_PIN, SCL_PIN);
  bars.begin(0x70);
  analogReadResolution(12);
  setLights(false);
  setBars(0);
}

void loop() {
  bool ask = digitalRead(ASK_PIN);
  bool pressed = lastAsk == HIGH && ask == LOW;
  lastAsk = ask;
  unsigned long now = millis();
  unsigned long elapsed = now - phaseStart;

  if (phase == WAITING && pressed) {
    long raw = analogRead(POT_PIN);
    walkMs = map(raw, 0, 4095, 5000, 15000);  // 5 to 15 seconds of walk time
    phase = PRE_WALK;
    phaseStart = now;
  }

  switch (phase) {
    case WAITING:
      setLights(false);
      setBars(0);
      break;
    case PRE_WALK:
      setLights(false);
      setBars(24);
      if (elapsed >= WAIT_MS) { phase = WALKING; phaseStart = now; }
      break;
    case WALKING: {
      setLights(true);
      unsigned long left = (elapsed < walkMs) ? walkMs - elapsed : 0;
      setBars(map(left, 0, walkMs, 0, 24));
      unsigned long gap = (left < 3000) ? 250 : 800;      // faster beeps near the end
      if (now - lastBeep >= gap) { tone(BUZZ_PIN, 1800, 60); lastBeep = now; }
      if (elapsed >= walkMs) { phase = COOLDOWN; phaseStart = now; }
      break;
    }
    case COOLDOWN:
      setLights(false);
      setBars(0);
      noTone(BUZZ_PIN);
      if (elapsed >= COOLDOWN_MS) phase = WAITING;
      break;
  }
  delay(20);
}
