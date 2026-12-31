// Rotary level bar on a QT Py ESP32-S3.
// STEMMA QT rotary encoder (seesaw, address 0x36; its switch is seesaw pin 24) and a 24-segment bargraph
// share the I2C bus (SDA, SCL). Mute button A0 to GND, buzzer A2, alarm lamp A3.
#include <Wire.h>
#include <Preferences.h>
#include <Adafruit_seesaw.h>
#include <Adafruit_LEDBackpack.h>
#include <Adafruit_GFX.h>

const int MUTE_PIN = A0;
const int BUZZ_PIN = A2;
const int LAMP_PIN = A3;
const int ENC_SWITCH = 24;       // the encoder's push switch on the seesaw chip
const int ALARM_LEVEL = 22;
const int CALM_LEVEL = 20;

Adafruit_seesaw knob;
Adafruit_24bargraph bars;
Preferences prefs;
int level = 0;
int lastPosition = 0;
bool lastSwitch = true;
bool muted = false;
bool lastMute = HIGH;
bool alarmActive = false;

void drawBars() {
  for (int i = 0; i < 24; i++) {
    uint8_t colour = LED_OFF;
    if (i < level) colour = (i < 16) ? LED_GREEN : (i < 21 ? LED_YELLOW : LED_RED);
    bars.setBar(i, colour);
  }
  bars.writeDisplay();
}

void setup() {
  Serial.begin(115200);
  pinMode(MUTE_PIN, INPUT_PULLUP);
  pinMode(LAMP_PIN, OUTPUT);
  Wire.begin();
  if (!knob.begin(0x36)) {
    Serial.println("rotary encoder not found");
    while (true) delay(1000);
  }
  knob.pinMode(ENC_SWITCH, INPUT_PULLUP);
  bars.begin(0x70);
  prefs.begin("level", false);
  level = prefs.getInt("level", 0);
  lastPosition = knob.getEncoderPosition();
  drawBars();
}

void loop() {
  int pos = knob.getEncoderPosition();
  if (pos != lastPosition) {
    level = constrain(level + (pos - lastPosition), 0, 24);
    lastPosition = pos;
    drawBars();
    Serial.print("level "); Serial.println(level);
  }

  bool sw = knob.digitalRead(ENC_SWITCH);
  if (lastSwitch == true && sw == false) {          // knob pressed: save and beep
    prefs.putInt("level", level);
    tone(BUZZ_PIN, 1500, 80);
    Serial.println("saved");
  }
  lastSwitch = sw;

  bool mute = digitalRead(MUTE_PIN);
  if (lastMute == HIGH && mute == LOW) muted = !muted;   // mute button toggles the alarm
  lastMute = mute;

  if (level >= ALARM_LEVEL) alarmActive = true;
  if (level < CALM_LEVEL) { alarmActive = false; muted = false; }
  bool lampOn = alarmActive;
  digitalWrite(LAMP_PIN, lampOn);
  if (alarmActive && !muted) {
    tone(BUZZ_PIN, 1000, 60);
    delay(400);
  }
  delay(20);
}
