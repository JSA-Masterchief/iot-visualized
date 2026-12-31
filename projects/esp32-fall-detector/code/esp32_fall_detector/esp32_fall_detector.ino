// Fall detector on an Adafruit ESP32 Feather V2.
// LIS3DH on the I2C bus at 0x19 (SDO open). Buzzer on GPIO13, LED on GPIO27.
// A fall is a short free fall (total acceleration near 0) followed by an impact.

#include <Wire.h>
#include <Adafruit_LIS3DH.h>
#include <Adafruit_Sensor.h>

const int BUZZ_PIN = 13;
const int LED_PIN = 27;
const float FREE_LIMIT = 3.0;        // m/s2: below this the sensor is nearly weightless
const unsigned long FREE_MS = 80;    // free fall must last at least this long
const float IMPACT_LIMIT = 25.0;     // m/s2: a hard landing
const unsigned long IMPACT_WINDOW = 1000;

Adafruit_LIS3DH lis = Adafruit_LIS3DH();
unsigned long freeSince = 0;
unsigned long freeAt = 0;            // when the free fall was last seen
bool alarmOn = false;

void setAlarm(bool on) {
  alarmOn = on;
  digitalWrite(LED_PIN, on ? HIGH : LOW);
  if (!on) ledcWriteTone(BUZZ_PIN, 0);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(BUZZ_PIN, 2500, 8);
  ledcWriteTone(BUZZ_PIN, 0);
  if (!lis.begin(0x19)) {
    Serial.println("LIS3DH not found at 0x19. Check the wiring and CS.");
    while (true) delay(1000);
  }
  lis.setRange(LIS3DH_RANGE_8_G);
}

void loop() {
  sensors_event_t event;
  lis.getEvent(&event);
  float x = event.acceleration.x;
  float y = event.acceleration.y;
  float z = event.acceleration.z;
  float mag = sqrt(x * x + y * y + z * z);
  unsigned long now = millis();

  if (mag < FREE_LIMIT) {
    if (freeSince == 0) freeSince = now;
    if (now - freeSince >= FREE_MS) {
      freeAt = now;
      if (now - freeSince == FREE_MS) Serial.println("FREE FALL");
    }
  } else {
    freeSince = 0;
  }

  if (freeAt != 0 && mag > IMPACT_LIMIT && now - freeAt < IMPACT_WINDOW && !alarmOn) {
    Serial.println("IMPACT: fall detected");
    setAlarm(true);
    freeAt = 0;
  }

  if (alarmOn) {
    ledcWriteTone(BUZZ_PIN, (now / 250) % 2 ? 2500 : 1800);
  }

  // The feather's reset button silences the alarm when the board restarts.
  Serial.printf("|a| = %.1f m/s2\n", mag);
  delay(20);
}
