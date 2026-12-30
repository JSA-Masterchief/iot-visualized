// Magnetic field detector: the LIS3MDL measures the field; the buzzer beeps faster as it changes.
// Wiring: LIS3MDL VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA
//         buzzer VCC -> 5V, GND -> GND_2, SIG -> D6
// Libraries: "Adafruit LIS3MDL", "Adafruit Unified Sensor"

#include <Wire.h>
#include <Adafruit_LIS3MDL.h>
#include <Adafruit_Sensor.h>

Adafruit_LIS3MDL mag;
const int BUZZER_PIN = 6;
float baseline = 0.0;                   // field strength with nothing nearby, in microtesla

float fieldStrength() {
  sensors_event_t event;
  mag.getEvent(&event);
  float x = event.magnetic.x;
  float y = event.magnetic.y;
  float z = event.magnetic.z;
  return sqrt(x * x + y * y + z * z);
}

void setup() {
  Serial.begin(9600);
  pinMode(BUZZER_PIN, OUTPUT);
  Wire.begin();
  if (!mag.begin_I2C()) {
    Serial.println("LIS3MDL not found: check wiring");
    while (true) {}
  }
  float sum = 0.0;                      // average 3 seconds of readings for the baseline
  for (int i = 0; i < 30; i++) {
    sum += fieldStrength();
    delay(100);
  }
  baseline = sum / 30.0;
  Serial.print("baseline uT: ");
  Serial.println(baseline, 1);
}

void loop() {
  float change = abs(fieldStrength() - baseline);
  Serial.println(change, 1);

  if (change < 5.0) {                   // quiet: no beeping
    digitalWrite(BUZZER_PIN, LOW);
    delay(200);
    return;
  }
  // The bigger the change, the shorter the gap between beeps: 800 ms down to 60 ms.
  int gap = constrain(map((long)change, 5, 150, 800, 60), 60, 800);
  tone(BUZZER_PIN, 2000, 40);
  delay(gap);
}
