// Bike tilt alarm on a XIAO ESP32-C6, pads D-names as wired:
// tilt switch D3, arm button D4 (to GND), siren D5, green LED D6, red LED D10, OLED on I2C (SDA D8, SCL D9).
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int TILT_PIN = D3;
const int ARM_PIN = D4;
const int SIREN_PIN = D5;
const int GREEN_LED = D6;
const int RED_LED = D10;
const int SDA_PIN = D8;
const int SCL_PIN = D9;

enum Mode { DISARMED, COUNTDOWN, ARMED, ALARM };
Mode mode = DISARMED;

Adafruit_SSD1306 display(128, 32, &Wire, -1);
bool restLevel = false;          // the tilt reading when the bike was armed
bool lastArm = HIGH;
unsigned long countdownStart = 0;
unsigned long alarmStart = 0;
unsigned long lastBlink = 0;
bool blinkOn = false;
int lastSecondsShown = -1;

void showScreen(const char *line1, const char *line2) {
  display.clearDisplay();
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(line1);
  display.setTextSize(2);
  display.setCursor(0, 14);
  display.print(line2);
  display.display();
}

void setSiren(bool on) {
  if (on) tone(SIREN_PIN, 2200); else noTone(SIREN_PIN);
}

void enterArmed() {
  restLevel = digitalRead(TILT_PIN);
  mode = ARMED;
  digitalWrite(GREEN_LED, HIGH);
  digitalWrite(RED_LED, LOW);
  showScreen("ARMED", "bike locked");
}

void enterDisarmed() {
  mode = DISARMED;
  setSiren(false);
  digitalWrite(GREEN_LED, LOW);
  digitalWrite(RED_LED, LOW);
  showScreen("DISARMED", "press to arm");
}

void setup() {
  pinMode(TILT_PIN, INPUT);
  pinMode(ARM_PIN, INPUT_PULLUP);
  pinMode(GREEN_LED, OUTPUT);
  pinMode(RED_LED, OUTPUT);
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
  enterDisarmed();
}

void loop() {
  bool arm = digitalRead(ARM_PIN);
  bool pressed = (lastArm == HIGH && arm == LOW);
  lastArm = arm;
  if (pressed) delay(30);                      // debounce

  bool tilted = digitalRead(TILT_PIN) != restLevel;

  switch (mode) {
    case DISARMED:
      if (pressed) { countdownStart = millis(); mode = COUNTDOWN; lastSecondsShown = -1; }
      break;

    case COUNTDOWN: {
      int left = 5 - (int)((millis() - countdownStart) / 1000);
      if (left != lastSecondsShown) {
        lastSecondsShown = left;
        showScreen("ARMING IN", String(left).c_str());
      }
      digitalWrite(GREEN_LED, (millis() / 250) % 2);
      if (left <= 0) enterArmed();
      if (pressed) enterDisarmed();
      break;
    }

    case ARMED:
      if (pressed) { enterDisarmed(); break; }
      if (tilted) {
        mode = ALARM;
        alarmStart = millis();
        showScreen("ALARM", "bike moved!");
      }
      break;

    case ALARM:
      if (pressed) { enterDisarmed(); break; }
      if (millis() - lastBlink > 150) {          // flash the red LED and pulse the siren
        lastBlink = millis();
        blinkOn = !blinkOn;
        digitalWrite(RED_LED, blinkOn);
        setSiren(blinkOn);
      }
      break;
  }
}
