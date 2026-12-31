// Light-sensing blind on an ESP32-S3: BH1750 on I2C (SDA GPIO10, SCL GPIO9), servo signal GPIO1, mode button GPIO6 to GND.
// Short press: from automatic it switches to manual; in manual it swings the blind.
// Long press (over 1 second): back to automatic.
#include <Wire.h>
#include <BH1750.h>

const int SDA_PIN = 10;
const int SCL_PIN = 9;
const int SERVO_PIN = 1;
const int BUTTON_PIN = 6;
const float BRIGHT_LUX = 800.0;    // above this the blind closes
const float DARK_LUX = 200.0;      // below this the blind opens
const int OPEN_DEG = 150;
const int CLOSED_DEG = 20;

BH1750 light;
bool automatic = true;
bool wasPressed = false;
unsigned long pressedAt = 0;
int angle = OPEN_DEG;

void servoAngle(int deg) {
  int us = map(deg, 0, 180, 500, 2500);     // 50 Hz pulse, 500 to 2500 microseconds
  ledcWrite(SERVO_PIN, (uint32_t)us * 65535UL / 20000UL);
}

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  light.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
  ledcAttach(SERVO_PIN, 50, 16);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  servoAngle(angle);
}

void loop() {
  bool pressed = digitalRead(BUTTON_PIN) == LOW;
  if (pressed && !wasPressed) pressedAt = millis();
  if (!pressed && wasPressed) {                         // a release decides what the press did
    if (millis() - pressedAt > 1000) automatic = true;  // long press: automatic
    else if (automatic) automatic = false;              // short press: take manual control
    else angle = (angle == OPEN_DEG) ? CLOSED_DEG : OPEN_DEG;   // short press in manual: swing
  }
  wasPressed = pressed;

  float lux = light.readLightLevel();
  if (automatic) {
    if (lux > BRIGHT_LUX) angle = CLOSED_DEG;           // bright: tilt the blind shut
    else if (lux < DARK_LUX) angle = OPEN_DEG;          // dark: open it
    // between the two limits the blind stays where it is (hysteresis)
  }
  servoAngle(angle);

  Serial.print("lux "); Serial.print(lux, 0);
  Serial.print("  blind "); Serial.print(angle);
  Serial.println(automatic ? " auto" : " manual");
  delay(50);
}
