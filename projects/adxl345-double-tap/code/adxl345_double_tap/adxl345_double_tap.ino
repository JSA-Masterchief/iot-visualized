// Double-tap buzzer: a sharp jolt on the ADXL345 counts as a tap; two taps within 500 ms chirp the buzzer.
// Wiring: ADXL345 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (INT empty)
//         Grove buzzer VCC -> 5V, GND -> GND_1, SIG -> D6
// Libraries: "Adafruit ADXL345", "Adafruit Unified Sensor"

#include <Wire.h>
#include <Adafruit_ADXL345_U.h>

Adafruit_ADXL345_Unified accel(12345);
const int BUZZER_PIN = 6;
const float TAP_SIZE = 20.0;          // m/s^2 change between readings that counts as a tap
const unsigned long PAIR_MS = 500;    // two taps this close together make a double tap

float lastMag = 9.8;
unsigned long firstTapAt = 0;
bool waitingForSecond = false;

void setup() {
  Serial.begin(9600);
  pinMode(BUZZER_PIN, OUTPUT);
  if (!accel.begin()) {
    Serial.println("ADXL345 not found: check wiring");
    while (true) {}
  }
  accel.setRange(ADXL345_RANGE_4_G);
}

void loop() {
  sensors_event_t event;
  accel.getEvent(&event);
  float x = event.acceleration.x;
  float y = event.acceleration.y;
  float z = event.acceleration.z;
  float mag = sqrt(x * x + y * y + z * z);

  bool tap = abs(mag - lastMag) > TAP_SIZE;
  lastMag = mag;

  unsigned long now = millis();
  if (waitingForSecond && now - firstTapAt > PAIR_MS) {
    waitingForSecond = false;          // the second tap was too late: start again
  }
  if (tap && !waitingForSecond) {
    Serial.println("tap");
    waitingForSecond = true;
    firstTapAt = now;
    delay(150);                        // ignore the ringing that follows a tap
  } else if (tap && waitingForSecond && now - firstTapAt > 150) {
    Serial.println("double tap");
    tone(BUZZER_PIN, 2000, 120);
    waitingForSecond = false;
    delay(300);
  }
  delay(10);
}
