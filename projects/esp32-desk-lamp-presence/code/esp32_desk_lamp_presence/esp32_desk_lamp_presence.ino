// Desk lamp on an Adafruit ESP32 Feather V2.
// PIR OUT on GPIO32, light sensor (TEMT6000) on GPIO34 (A2), brightness knob on
// GPIO25 (A1), RGB lamp on GPIO13 / GPIO27 / GPIO33, mode button on GPIO14.

const int PIR_PIN = 32;
const int LIGHT_PIN = 34;
const int DIAL_PIN = 25;
const int MODE_PIN = 14;
const int RED_PIN = 13;
const int GREEN_PIN = 27;
const int BLUE_PIN = 33;

const int DARK_MV = 800;               // lamp needs the room darker than this (calibrate)
const unsigned long HOLD_MS = 60000;   // stay on this long after the last movement

struct Preset { uint8_t r, g, b; };
const Preset PRESETS[3] = {
  {255, 130, 40},    // warm
  {170, 215, 255},   // cool
  {255, 255, 255}    // neutral
};
int preset = 0;
bool lastMode = HIGH;
unsigned long lastMotion = 0;
bool lampOn = false;

void setColour(uint8_t r, uint8_t g, uint8_t b, uint8_t level) {
  ledcWrite(RED_PIN, (uint32_t)r * level / 255);
  ledcWrite(GREEN_PIN, (uint32_t)g * level / 255);
  ledcWrite(BLUE_PIN, (uint32_t)b * level / 255);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  pinMode(MODE_PIN, INPUT_PULLUP);
  ledcAttach(RED_PIN, 5000, 8);
  ledcAttach(GREEN_PIN, 5000, 8);
  ledcAttach(BLUE_PIN, 5000, 8);
  setColour(0, 0, 0, 0);
  analogReadResolution(12);
}

void loop() {
  if (digitalRead(PIR_PIN) == HIGH) lastMotion = millis();
  bool present = (lastMotion != 0) && (millis() - lastMotion < HOLD_MS);

  int mv = analogReadMilliVolts(LIGHT_PIN);
  bool dark = mv < DARK_MV;

  bool m = digitalRead(MODE_PIN);
  if (lastMode == HIGH && m == LOW) {
    preset = (preset + 1) % 3;
    delay(30);
  }
  lastMode = m;

  lampOn = present && dark;
  int level = map(analogRead(DIAL_PIN), 0, 4095, 0, 255);
  if (lampOn) {
    setColour(PRESETS[preset].r, PRESETS[preset].g, PRESETS[preset].b, level);
  } else {
    setColour(0, 0, 0, 0);
  }

  Serial.printf("light=%d mV dark=%d present=%d lamp=%d level=%d preset=%d\n",
                mv, dark, present, lampOn, level, preset);
  delay(200);
}
